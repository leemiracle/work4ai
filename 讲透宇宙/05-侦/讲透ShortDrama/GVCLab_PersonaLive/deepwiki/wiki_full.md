# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



This document provides an overview of the initial setup process for PersonaLive. It covers the prerequisites, setup workflow, and verification steps needed to run portrait animation inference. The setup process involves three main stages: environment installation, model weight acquisition, and optional optimization setup.

For detailed step-by-step installation instructions, see [Installation](#2.1). For weight download procedures, see [Model Weights Setup](#2.2). For your first animation generation, see [Quick Start Guide](#2.3).

## Prerequisites and System Requirements

PersonaLive requires specific hardware and software prerequisites before beginning the setup process.

### Hardware Requirements

| Component | Minimum Requirement | Notes |
|-----------|-------------------|-------|
| GPU | NVIDIA GPU with ~12GB VRAM | RTX 3090, RTX 4090, A100, H100, or equivalent |
| RAM | 16GB+ | System memory for data loading |
| Disk Space | ~30GB | For weights, dependencies, and ONNX/TensorRT models |

### Software Requirements

| Component | Version | Purpose |
|-----------|---------|---------|
| Python | 3.10 | Core runtime environment |
| CUDA | 11.8+ or 12.1+ | GPU acceleration |
| conda/miniconda | Latest | Environment management |
| Node.js | 18+ | Frontend build (online mode only) |
| npm | Latest | Frontend dependencies (online mode only) |

**Sources:** [README.md:40-53](), [README.md:109-113](), [README.md:117-123]()

## Setup Overview

The PersonaLive setup process follows a staged approach with optional optimization paths. Each stage builds upon the previous one, enabling users to start quickly and optimize later.

```mermaid
graph TB
    subgraph "Stage 1: Base Environment"
        Clone["git clone<br/>GVCLab/PersonaLive"]
        CondaEnv["conda create -n personalive<br/>python=3.10"]
        BaseReq["pip install -r<br/>requirements_base.txt"]
    end
    
    subgraph "Stage 2: Model Weights"
        WeightChoice{"Weight Download<br/>Method"}
        AutoDL["python tools/download_weights.py<br/>(Automatic)"]
        ManualDL["Manual Download<br/>(Google Drive/Baidu/ModelScope)"]
        WeightOrg["Organize in<br/>pretrained_weights/"]
    end
    
    subgraph "Stage 3: Inference Mode Setup"
        ModeChoice{"Inference Mode"}
        OfflineReady["Offline Ready<br/>inference_offline.py"]
        WebSetup["Frontend Build<br/>source web_start.sh"]
        OnlineReady["Online Ready<br/>inference_online.py"]
    end
    
    subgraph "Stage 4: Optimization (Optional)"
        OptChoice{"Optimization Level"}
        XFormers["xformers<br/>(Memory Efficient)"]
        TRTSetup["requirements_trt.txt<br/>torch2trt.py"]
        TRTReady["TensorRT Engines<br/>~2x Speed"]
    end
    
    Clone --> CondaEnv
    CondaEnv --> BaseReq
    
    BaseReq --> WeightChoice
    WeightChoice --> AutoDL
    WeightChoice --> ManualDL
    AutoDL --> WeightOrg
    ManualDL --> WeightOrg
    
    WeightOrg --> ModeChoice
    ModeChoice --> OfflineReady
    ModeChoice --> WebSetup
    WebSetup --> OnlineReady
    
    OfflineReady --> OptChoice
    OnlineReady --> OptChoice
    OptChoice --> XFormers
    OptChoice --> TRTSetup
    TRTSetup --> TRTReady
    
    XFormers -.enables.-> OfflineReady
    XFormers -.enables.-> OnlineReady
    TRTReady -.enables.-> OfflineReady
    TRTReady -.enables.-> OnlineReady
```

**Diagram: PersonaLive Setup Workflow**

**Sources:** [README.md:40-60](), [README.md:96-147]()

## Setup Stages and File Mapping

The following table maps each setup stage to the specific files, commands, and outputs involved:

| Stage | Files/Scripts | Commands | Outputs | Duration |
|-------|--------------|----------|---------|----------|
| **Environment** | `requirements_base.txt` | `conda create`, `pip install` | Conda environment `personalive` | ~5 min |
| **Weights (Auto)** | `tools/download_weights.py` | `python tools/download_weights.py` | `pretrained_weights/*` | ~20 min |
| **Weights (Manual)** | N/A | Download & extract archives | `pretrained_weights/*` | ~10 min |
| **Web Frontend** | `web_start.sh`, `webcam/frontend/*` | `source web_start.sh` | `webcam/frontend/build/*` | ~3 min |
| **TensorRT** | `requirements_trt.txt`, `torch2trt.py` | `pip install`, `python torch2trt.py` | `pretrained_weights/tensorrt/*.engine` | ~25 min |

**Sources:** [README.md:40-148]()

## Inference Mode Selection

After completing the base setup (Stages 1-2), you can choose between two inference modes depending on your use case:

```mermaid
graph LR
    subgraph "Setup Complete"
        BaseEnv["Base Environment<br/>+ Model Weights"]
    end
    
    subgraph "Offline Mode"
        OfflineScript["inference_offline.py"]
        OfflineConfig["configs/personalive_offline.yaml"]
        
        OfflineOpts["Options:<br/>--L (max frames)<br/>--use_xformers<br/>--stream_gen<br/>--reference_image<br/>--driving_video"]
        
        OfflineOut["Output:<br/>Fixed-length video file<br/>in output/"]
    end
    
    subgraph "Online Mode"
        WebBuild["source web_start.sh<br/>(first time only)"]
        OnlineScript["inference_online.py"]
        OnlineConfig["configs/personalive_online.yaml"]
        
        OnlineOpts["Options:<br/>--acceleration<br/>(none/xformers/tensorrt)<br/>--port 7860"]
        
        OnlineOut["Output:<br/>WebSocket stream<br/>at http://0.0.0.0:7860"]
    end
    
    BaseEnv --> OfflineScript
    BaseEnv --> WebBuild
    
    OfflineScript --> OfflineConfig
    OfflineConfig --> OfflineOpts
    OfflineOpts --> OfflineOut
    
    WebBuild --> OnlineScript
    OnlineScript --> OnlineConfig
    OnlineConfig --> OnlineOpts
    OnlineOpts --> OnlineOut
```

**Diagram: Inference Mode Entry Points**

### Offline Mode Characteristics

- **Entry point:** `inference_offline.py`
- **Use case:** Batch video generation, fixed-length output
- **Configuration:** `configs/personalive_offline.yaml`
- **Memory:** Supports streaming strategy (`--stream_gen`) for 12GB VRAM
- **Output:** Video file saved to `output/` directory
- **Acceleration:** xformers (default) or TensorRT (if built)

### Online Mode Characteristics

- **Entry point:** `inference_online.py`
- **Use case:** Real-time webcam streaming, interactive animation
- **Configuration:** `configs/personalive_online.yaml`
- **Requirements:** Web frontend built via `web_start.sh`
- **Output:** Live stream via WebSocket, browser UI at port 7860
- **Acceleration:** none (RTX 50-series), xformers, or TensorRT

**Sources:** [README.md:96-113](), [README.md:115-163]()

## Weight Directory Structure

After completing Stage 2 (Model Weights Setup), the `pretrained_weights/` directory must contain the following structure:

```mermaid
graph TB
    Root["pretrained_weights/"]
    
    subgraph "PersonaLive Components"
        PL["personalive/"]
        DenUNet["denoising_unet.pth"]
        MotEnc["motion_encoder.pth"]
        MotExt["motion_extractor.pth"]
        PoseG["pose_guider.pth"]
        RefUNet["reference_unet.pth"]
        TempMod["temporal_module.pth"]
    end
    
    subgraph "Base Models"
        VAEDir["sd-vae-ft-mse/"]
        VAEBin["diffusion_pytorch_model.bin"]
        VAECfg["config.json"]
        
        SDDir["sd-image-variations-diffusers/"]
        ImgEnc["image_encoder/"]
        UNetDir["unet/"]
        ModelIdx["model_index.json"]
    end
    
    subgraph "Optional Optimized Models"
        ONNXDir["onnx/"]
        ONNXUNet["unet_opt/unet_opt.onnx"]
        
        TRTDir["tensorrt/"]
        TRTEngine["unet_work.engine"]
    end
    
    Root --> PL
    Root --> VAEDir
    Root --> SDDir
    Root --> ONNXDir
    Root --> TRTDir
    
    PL --> DenUNet
    PL --> MotEnc
    PL --> MotExt
    PL --> PoseG
    PL --> RefUNet
    PL --> TempMod
    
    VAEDir --> VAEBin
    VAEDir --> VAECfg
    
    SDDir --> ImgEnc
    SDDir --> UNetDir
    SDDir --> ModelIdx
    
    ONNXDir --> ONNXUNet
    TRTDir --> TRTEngine
```

**Diagram: pretrained_weights Directory Structure**

The automatic download script (`tools/download_weights.py`) creates this structure by fetching from three Hugging Face repositories:
- `lambdalabs/sd-image-variations-diffusers` → `sd-image-variations-diffusers/`
- `stabilityai/sd-vae-ft-mse` → `sd-vae-ft-mse/`
- `huaichang/PersonaLive` → `personalive/`

The `onnx/` and `tensorrt/` directories are populated by `torch2trt.py` during optional TensorRT optimization.

**Sources:** [README.md:56-94](), [README.md:125-147]()

## Acceleration Options and Requirements

PersonaLive provides three acceleration levels with different setup requirements and performance characteristics:

| Acceleration | Setup Requirements | Performance | Compatibility | Use When |
|--------------|-------------------|-------------|---------------|----------|
| **none** | Base environment only | Baseline | RTX 50-series (Blackwell) | Testing or newest GPUs |
| **xformers** | Base environment (included) | Memory efficient | Most GPUs (except RTX 50) | Standard operation, 12GB VRAM |
| **tensorrt** | `requirements_trt.txt`<br/>`torch2trt.py` | ~2x speed improvement | Requires local build | Maximum performance |

### Acceleration Implementation Mapping

```mermaid
graph TB
    subgraph "Acceleration Selection"
        CLIArg["--acceleration flag<br/>(inference_online.py)"]
        CLIXF["--use_xformers flag<br/>(inference_offline.py)"]
    end
    
    subgraph "Configuration Files"
        OnlineCfg["personalive_online.yaml:<br/>acceleration: none/xformers/tensorrt"]
        OfflineCfg["personalive_offline.yaml:<br/>use_xformers: true/false"]
    end
    
    subgraph "Wrapper Selection"
        WrapperPy["src/wrapper.py:<br/>PersonaLive class"]
        WrapperTRT["src/wrapper_trt.py:<br/>PersonaLiveTRT class"]
    end
    
    subgraph "Model Loading"
        PyTorchModels["PyTorch .pth files<br/>pretrained_weights/personalive/"]
        TRTEngines["TensorRT .engine<br/>pretrained_weights/tensorrt/"]
    end
    
    CLIArg --> OnlineCfg
    CLIXF --> OfflineCfg
    
    OnlineCfg -->|none or xformers| WrapperPy
    OnlineCfg -->|tensorrt| WrapperTRT
    OfflineCfg --> WrapperPy
    
    WrapperPy --> PyTorchModels
    WrapperTRT --> TRTEngines
    WrapperTRT --> PyTorchModels
```

**Diagram: Acceleration Option Implementation**

**Notes:**
- xformers acceleration is enabled by default in offline mode (`--use_xformers True`)
- RTX 50-series (Blackwell architecture) users must disable xformers: `--use_xformers False`
- TensorRT engines are device-specific and must be rebuilt locally via `torch2trt.py`
- TensorRT conversion takes ~20 minutes and produces models in `pretrained_weights/tensorrt/`

**Sources:** [README.md:104-113](), [README.md:125-147](), [README.md:149-152]()

## Verification Steps

After completing the setup stages, verify your installation with these quick checks:

### 1. Environment Verification

```bash
conda activate personalive
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA Available: {torch.cuda.is_available()}')"
```

Expected output:
- PyTorch version 2.x
- CUDA Available: True

### 2. Weight Verification

```bash
ls pretrained_weights/personalive/
ls pretrained_weights/sd-vae-ft-mse/
ls pretrained_weights/sd-image-variations-diffusers/
```

Expected: All directories exist with `.pth` and `.bin` files

### 3. Offline Mode Verification

```bash
python inference_offline.py -L 10
```

Expected: Generates 10-frame video in `output/` directory without errors

### 4. Online Mode Verification (if web frontend built)

```bash
python inference_online.py --acceleration none
# Open http://localhost:7860 in browser
```

Expected: Web interface loads with upload and animation controls

**Sources:** [README.md:96-163]()

## Common Setup Scenarios

The following table shows typical setup paths for different use cases:

| Use Case | Required Stages | Commands | Total Time |
|----------|----------------|----------|------------|
| **Quick Test** | 1, 2, Offline | Base install + weight download | ~25 min |
| **Web Demo** | 1, 2, Web Frontend, Online | Add `web_start.sh` | ~30 min |
| **Production (Optimized)** | All stages + TensorRT | Full installation | ~50 min |
| **Development** | 1, 2, Offline (no TensorRT) | Minimal setup | ~25 min |

## Platform-Specific Notes

### RTX 50-Series (Blackwell Architecture)

Due to xformers incompatibility, always use:
```bash
python inference_offline.py --use_xformers False
python inference_online.py --acceleration none
```

For detailed guidance, see community contribution in [README.md:169]().

### Windows Users

- TensorRT conversion on Windows may require additional steps
- See community discussions linked in [README.md:171]()
- Consider using WSL2 for easier setup

### H100 Users

The included TensorRT engine (`pretrained_weights/tensorrt/unet_work.engine`) was built on H100 but should still be rebuilt locally:
```bash
python torch2trt.py
```

This ensures optimal performance and compatibility.

**Sources:** [README.md:109-113](), [README.md:147](), [README.md:165-176]()

## Next Steps

After completing the setup verification:

1. **For detailed installation:** See [Installation](#2.1) for step-by-step commands and troubleshooting
2. **For weight management:** See [Model Weights Setup](#2.2) for download options and organization
3. **For first animation:** See [Quick Start Guide](#2.3) for example workflows
4. **For offline processing:** See [Offline Inference](#4.1) for command-line parameters
5. **For real-time streaming:** See [Online Inference](#4.2) for WebUI usage
6. **For optimization:** See [Acceleration and Optimization](#4.3) for TensorRT details

**Sources:** [README.md:40-163]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/demo_1.gif
- assets/demo_2.gif
- requirements_base.txt
- requirements_trt.txt
- torch2trt.py

</details>



This page provides detailed instructions for setting up the PersonaLive development environment, including repository cloning, Python environment creation, and dependency installation. For information about downloading and organizing model weights, see [Model Weights Setup](#2.2). For running your first inference, see [Quick Start Guide](#2.3).

## Overview

PersonaLive requires:
- A conda-managed Python 3.10 environment
- PyTorch 2.1.0 with CUDA support
- Core dependencies from [requirements_base.txt:1-27]()
- Optional TensorRT dependencies from [requirements_trt.txt:1-7]() for acceleration
- Node.js 18+ (required only for web interface)

The installation follows a progressive path: base installation → optional TensorRT acceleration → optional web UI setup.

## System Requirements

| Component | Requirement | Notes |
|-----------|-------------|-------|
| **Operating System** | Linux (recommended) | Tested on Ubuntu |
| **GPU** | NVIDIA GPU with CUDA support | ~12GB VRAM for online inference |
| **CUDA** | Compatible with PyTorch 2.1.0 | Typically CUDA 11.8 or 12.1 |
| **Python** | 3.10 | Managed via conda |
| **Disk Space** | ~30GB | Includes dependencies and model weights |

**Sources:** [README.md:26-27]()

## Repository Setup

Clone the repository:

```bash
git clone https://github.com/GVCLab/PersonaLive
cd PersonaLive
```

Key directory structure:

```
PersonaLive/
├── configs/                    # YAML configuration files
├── src/                        # Core models and pipeline code
├── tools/                      # Utility scripts
├── webcam/                     # Web UI (Svelte frontend + FastAPI backend)
├── inference_offline.py        # Batch processing script
├── inference_online.py         # Real-time streaming script
├── torch2trt.py               # TensorRT conversion script
├── requirements_base.txt       # Core dependencies
├── requirements_trt.txt        # TensorRT dependencies
└── web_start.sh               # Frontend build script
```

**Sources:** [README.md:43-45]()

## Python Environment Setup

### Conda Environment Creation

Create and activate a Python 3.10 environment:

```bash
conda create -n personalive python=3.10
conda activate personalive
```

**Sources:** [README.md:48-49]()

### Environment Verification

After activation, verify the Python version:

```bash
python --version  # Should output: Python 3.10.x
```

## Dependency Installation

### Base Dependencies

Install core packages required for all inference modes:

```bash
pip install -r requirements_base.txt
```

This installs 27 packages including PyTorch, Diffusers, FastAPI, and computer vision libraries specified in [requirements_base.txt:1-27]().

**Sources:** [README.md:52](), [requirements_base.txt:1-27]()

### Dependency Architecture

Dependency structure across base and TensorRT packages:

```mermaid
graph TB
    subgraph "requirements_base.txt"
        subgraph "Deep Learning Framework"
            torch[torch 2.1.0]
            torchvision[torchvision 0.16.0]
            accelerate[accelerate 1.12.0]
            xformers[xformers 0.0.22.post7]
        end
        
        subgraph "Diffusion Models"
            diffusers[diffusers 0.27.0]
            transformers[transformers 4.36.2]
            peft[peft 0.10.0]
            einops[einops 0.8.1]
        end
        
        subgraph "Computer Vision"
            opencv[opencv_contrib_python 4.11.0.86]
            mediapipe[mediapipe 0.10.11]
            pillow[Pillow 11.3.0]
            av[av]
            decord[decord 0.6.0]
        end
        
        subgraph "Web Server"
            fastapi[fastapi 0.117.1]
            uvicorn[uvicorn standard]
            pydantic[pydantic 2.12.5]
            multipart[python-multipart]
        end
        
        subgraph "Configuration"
            omegaconf[omegaconf 2.3.0]
            hfhub[huggingface-hub 0.25.1]
            safetensors[safetensors 0.7.0]
        end
    end
    
    subgraph "requirements_trt.txt (Optional)"
        tensorrt[tensorrt 10.1.0]
        onnx[onnx 1.17.0]
        onnx_gs[onnx_graphsurgeon 0.5.8]
        onnx_simp[onnx_simplifier 0.4.36]
        onnxruntime[onnxruntime 1.16.3]
        pycuda[pycuda 2024.1.2]
    end
    
    torch --> diffusers
    torch --> inference[inference_offline.py<br/>inference_online.py]
    diffusers --> inference
    mediapipe --> inference
    fastapi --> inference
    
    tensorrt --> trt_convert[torch2trt.py]
    onnx --> trt_convert
    torch --> trt_convert
```

**Sources:** [requirements_base.txt:1-27](), [requirements_trt.txt:1-7]()

### Key Package Groups

**Base Dependencies** ([requirements_base.txt:1-27]()):

| Category | Packages | Purpose |
|----------|----------|---------|
| **Deep Learning** | `torch` 2.1.0, `torchvision` 0.16.0, `accelerate`, `xformers` | PyTorch framework with memory-efficient attention |
| **Diffusion Models** | `diffusers` 0.27.0, `transformers` 4.36.2, `peft`, `einops` | Stable Diffusion pipeline and CLIP encoder |
| **Computer Vision** | `opencv_contrib_python`, `mediapipe` 0.10.11, `pillow`, `av`, `decord` | Video processing and face landmark detection |
| **Web Server** | `fastapi` 0.117.1, `uvicorn`, `starlette`, `pydantic` | Real-time WebSocket streaming API |
| **Configuration** | `omegaconf` 2.3.0, `huggingface-hub`, `safetensors` | YAML config and model weight management |

**TensorRT Dependencies** ([requirements_trt.txt:1-7]()):

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorrt` | 10.1.0 | NVIDIA TensorRT inference optimization |
| `onnx` | 1.17.0 | ONNX model format support |
| `onnx_graphsurgeon` | 0.5.8 | ONNX graph manipulation |
| `onnx_simplifier` | 0.4.36 | ONNX model optimization |
| `onnxruntime` | 1.16.3 | ONNX Runtime execution |
| `pycuda` | 2024.1.2 | Python CUDA bindings |
| `colored` | 2.3.1 | Terminal output formatting |

**Sources:** [requirements_base.txt:1-27](), [requirements_trt.txt:1-7]()

### Installation Verification

Verify base dependencies:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
python -c "import diffusers; print(f'Diffusers: {diffusers.__version__}')"
python -c "import fastapi; print(f'FastAPI: {fastapi.__version__}')"
```

Expected output:
```
PyTorch: 2.1.0+cu118, CUDA: True
Diffusers: 0.27.0
FastAPI: 0.117.1
```

If `CUDA: False`, verify NVIDIA driver and CUDA toolkit installation.

**Sources:** [requirements_base.txt:1,6,8]()

## TensorRT Acceleration (Optional)

For ~2x inference speedup, install TensorRT dependencies and build optimized engines.

### TensorRT Installation

Install TensorRT-specific packages:

```bash
pip install -r requirements_trt.txt
```

**Known Issue:** If `pycuda` installation fails with "Failed to build wheel", install via conda instead:

```bash
conda install -c conda-forge pycuda "numpy<2.0"
# Comment out pycuda line in requirements_trt.txt
pip install -r requirements_trt.txt
```

**Sources:** [README.md:129-146](), [requirements_trt.txt:1-7]()

### Engine Conversion

Convert PyTorch models to TensorRT engines (~20 minutes):

```bash
python torch2trt.py
```

This executes the conversion pipeline defined in [torch2trt.py:1-131]():
1. Loads models: `UNet3DConditionModel`, `PoseGuider`, `MotEncoder`, `AutoencoderKL`
2. Exports ONNX graph to [torch2trt.py:93-103]()
3. Optimizes ONNX model at [torch2trt.py:118-121]()
4. Builds TensorRT engine at [torch2trt.py:123-129]()

Output: `pretrained_weights/tensorrt/unet_work.engine`

**Note:** TensorRT engines are device-specific. Re-run `torch2trt.py` on each target GPU.

**Sources:** [README.md:125-148](), [torch2trt.py:1-131]()

## Web Interface Prerequisites (Optional)

Online inference mode requires Node.js for the Svelte frontend. Skip if using only offline inference.

### Node.js Installation

Install Node.js 18+ via nvm:

```bash
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
source ~/.bashrc
nvm install 18
nvm use 18
```

Verify:

```bash
node --version  # v18.x.x
npm --version   # 9.x.x+
```

**Sources:** [README.md:119-121]()

### Frontend Build

Build the Svelte frontend:

```bash
source web_start.sh
```

The script [web_start.sh]() installs npm dependencies and builds the frontend located in `webcam/frontend/`.

**Sources:** [README.md:123]()

## Post-Installation Directory Structure

After full installation with all optional components:

```mermaid
graph TB
    root[PersonaLive/]
    
    root --> configs[configs/]
    root --> src[src/]
    root --> tools[tools/]
    root --> webcam[webcam/]
    root --> scripts[Scripts]
    root --> reqs[Requirements]
    
    configs --> offline_yaml[personalive_offline.yaml]
    configs --> online_yaml[personalive_online.yaml]
    configs --> inference_yaml[inference_stage3.yaml]
    
    src --> models[models/]
    src --> pipelines[pipelines/]
    src --> wrapper[wrapper.py<br/>wrapper_trt.py]
    
    models --> unet[unet_3d_explicit_reference.py]
    models --> motion[motion_encoder/]
    models --> pose[pose_guider.py]
    
    webcam --> frontend[frontend/<br/>Svelte SPA]
    webcam --> backend[inference_online.py<br/>FastAPI server]
    webcam --> build[node_modules/<br/>npm packages]
    
    scripts --> offline[inference_offline.py<br/>Batch processing]
    scripts --> online[inference_online.py<br/>WebSocket streaming]
    scripts --> convert[torch2trt.py<br/>TensorRT conversion]
    
    reqs --> base[requirements_base.txt<br/>27 packages]
    reqs --> trt[requirements_trt.txt<br/>7 packages]
    
    tools --> download[download_weights.py<br/>Model downloader]
```

**Sources:** [README.md:43-123]()

## Next Steps

After completing installation:

1. **Download Model Weights**: Follow [Model Weights Setup](#2.2) to download and organize the pretrained models
2. **Run First Inference**: See [Quick Start Guide](#2.3) for simple usage examples
3. **Configure System**: Review [Configuration Files Overview](#5.1) to understand YAML parameters

For troubleshooting installation issues, see [Troubleshooting](#8).

## Installation Flow Summary

Complete installation workflow with optional components:

```mermaid
graph TB
    start[Start] --> clone[git clone PersonaLive]
    clone --> conda[conda create -n personalive python=3.10]
    conda --> activate[conda activate personalive]
    activate --> base_deps[pip install -r requirements_base.txt]
    base_deps --> verify[Verify: torch, diffusers, fastapi]
    
    verify --> use_case{Select Use Case}
    
    use_case -->|Offline Only| complete[Installation Complete]
    
    use_case -->|Online WebUI| web_path[Web UI Path]
    web_path --> nodejs[Install Node.js 18+]
    nodejs --> web_build[source web_start.sh]
    web_build --> complete
    
    use_case -->|TensorRT Acceleration| trt_path[TensorRT Path]
    trt_path --> trt_deps[pip install -r requirements_trt.txt]
    trt_deps --> trt_convert[python torch2trt.py]
    trt_convert --> complete
    
    complete --> next[Next: Download Weights<br/>see section 2.2]
```

**Sources:** [README.md:43-148](), [requirements_base.txt:1-27](), [requirements_trt.txt:1-7]()

---

**Key Files Referenced:**
- [README.md:30-94]() - Installation instructions and setup commands
- [requirements.txt:1-35]() - Complete dependency specifications

---

# Page: Model Weights Setup

# Model Weights Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- tools/download_weights.py

</details>



This document provides instructions for downloading and organizing the pre-trained model weights required to run PersonaLive. The system requires weights from three Hugging Face repositories totaling approximately 8-10GB of storage. For information about converting these weights to TensorRT for acceleration, see [Acceleration and Optimization](#4.3).

---

## Overview

PersonaLive requires three categories of model weights:

1. **Base Stable Diffusion Components** - UNet and CLIP image encoder from the sd-image-variations model
2. **VAE Weights** - Variational autoencoder for latent space encoding/decoding
3. **PersonaLive-Specific Components** - Six custom modules trained for portrait animation

These weights can be obtained through automated download or manual download from mirror sources.

---

## Download Methods

### Method 1: Automatic Download (Recommended)

The [tools/download_weights.py:1-74]() script automatically downloads all required weights from Hugging Face Hub:

```bash
python tools/download_weights.py
```

This script executes three download functions sequentially:

**Sources:** [tools/download_weights.py:70-73](), [README.md:55-60]()

---

### Method 2: Manual Download

For users without direct access to Hugging Face Hub or experiencing slow download speeds, weights can be manually downloaded from alternative sources and placed in the `./pretrained_weights` directory:

| Source | Description |
|--------|-------------|
| **Google Drive** | Full weight package with all components |
| **Baidu Netdisk** | Mirror for users in China (password: `gj64`) |
| **ModelScope** | Alternative Hugging Face mirror |
| **Hugging Face Hub** | Original source repositories |

**Sources:** [README.md:62-64]()

---

## Weight Components and Sources

The following diagram shows the relationship between Hugging Face repositories and local weight files:

```mermaid
graph TB
    subgraph HF["Hugging Face Hub Repositories"]
        REPO1["lambdalabs/sd-image-variations-diffusers"]
        REPO2["stabilityai/sd-vae-ft-mse"]
        REPO3["huaichang/PersonaLive"]
    end
    
    subgraph LocalStorage["Local: ./pretrained_weights/"]
        subgraph SD["sd-image-variations-diffusers/"]
            SDUNet["unet/diffusion_pytorch_model.bin<br/>unet/config.json"]
            SDEncoder["image_encoder/pytorch_model.bin<br/>image_encoder/config.json"]
            SDIndex["model_index.json"]
        end
        
        subgraph VAE["sd-vae-ft-mse/"]
            VAEModel["diffusion_pytorch_model.bin"]
            VAEConfig["config.json"]
        end
        
        subgraph PL["personalive/"]
            DenUNet["denoising_unet.pth"]
            MotEnc["motion_encoder.pth"]
            MotExt["motion_extractor.pth"]
            PoseG["pose_guider.pth"]
            RefUNet["reference_unet.pth"]
            TempMod["temporal_module.pth"]
        end
    end
    
    REPO1 -->|"prepare_base_model()"| SD
    REPO2 -->|"prepare_vae()"| VAE
    REPO3 -->|"prepare_personalive()"| PL
```

**Sources:** [tools/download_weights.py:6-68](), [README.md:66-94]()

---

## Weight Component Details

### Base Stable Diffusion Components

Downloaded by [tools/download_weights.py:6-24]() from `lambdalabs/sd-image-variations-diffusers`:

| File | Purpose | Size |
|------|---------|------|
| `unet/diffusion_pytorch_model.bin` | Base UNet architecture for diffusion | ~3.4GB |
| `unet/config.json` | UNet configuration | ~1KB |
| `image_encoder/pytorch_model.bin` | CLIP vision encoder | ~1.7GB |
| `image_encoder/config.json` | CLIP encoder configuration | ~1KB |
| `model_index.json` | Pipeline component index | ~1KB |

These provide the foundational generative capabilities adapted from Stable Diffusion.

---

### VAE Components

Downloaded by [tools/download_weights.py:27-45]() from `stabilityai/sd-vae-ft-mse`:

| File | Purpose | Size |
|------|---------|------|
| `diffusion_pytorch_model.bin` | VAE encoder/decoder weights | ~335MB |
| `config.json` | VAE architecture configuration | ~1KB |

The VAE handles conversion between image space and latent space during generation.

---

### PersonaLive-Specific Components

Downloaded by [tools/download_weights.py:47-68]() from `huaichang/PersonaLive`:

| File | Purpose | Code Reference |
|------|---------|----------------|
| `denoising_unet.pth` | 3D UNet for video generation | Used in `wrapper.py` and `wrapper_trt.py` |
| `motion_encoder.pth` | Encodes facial motion features | Motion conditioning in generation pipeline |
| `motion_extractor.pth` | Extracts 3D keypoints from frames | Pose processing in preprocessing |
| `pose_guider.pth` | Provides pose conditioning | Guides spatial generation |
| `reference_unet.pth` | Extracts reference attention features | Reference image processing |
| `temporal_module.pth` | Ensures temporal consistency | Frame-to-frame coherence |

Each component plays a specific role in the portrait animation pipeline as detailed in [Model Components](#3.2).

**Sources:** [tools/download_weights.py:47-68](), [README.md:74-80]()

---

## Expected Directory Structure

After downloading all weights, your directory structure should match this layout:

```
pretrained_weights/
├── sd-image-variations-diffusers/
│   ├── image_encoder/
│   │   ├── config.json
│   │   └── pytorch_model.bin
│   ├── unet/
│   │   ├── config.json
│   │   └── diffusion_pytorch_model.bin
│   └── model_index.json
├── sd-vae-ft-mse/
│   ├── config.json
│   └── diffusion_pytorch_model.bin
├── personalive/
│   ├── denoising_unet.pth
│   ├── motion_encoder.pth
│   ├── motion_extractor.pth
│   ├── pose_guider.pth
│   ├── reference_unet.pth
│   └── temporal_module.pth
├── onnx/                          # Optional, created by torch2trt.py
│   └── unet_opt/
│       ├── unet_opt.onnx
│       └── unet_opt.onnx.data
└── tensorrt/                      # Optional, created by torch2trt.py
    └── unet_work.engine
```

**Sources:** [README.md:66-94]()

---

## Optional Optimization Files

The following directories contain optimized model formats and are **not** required for initial setup:

### ONNX Intermediate Representation

Located in `pretrained_weights/onnx/`, these files are generated by running [torch2trt.py]() and serve as an intermediate format during TensorRT conversion:

- `unet_opt/unet_opt.onnx` - ONNX export of the denoising UNet
- `unet_opt/unet_opt.onnx.data` - External data tensor storage

### TensorRT Engine

Located in `pretrained_weights/tensorrt/`, this file provides approximately 2x inference speedup:

- `unet_work.engine` - Device-specific TensorRT engine

⚠️ **Important:** The TensorRT engine is device-specific and should be rebuilt locally by running `python torch2trt.py` after installing TensorRT dependencies. For detailed instructions, see [Acceleration and Optimization](#4.3).

**Sources:** [README.md:69-73](), [README.md:92-93](), [README.md:125-147]()

---

## Download Script Implementation

The automatic download process uses three specialized functions:

```mermaid
graph LR
    Script["download_weights.py<br/>main execution"]
    
    subgraph Functions["Download Functions"]
        F1["prepare_base_model()"]
        F2["prepare_vae()"]
        F3["prepare_personalive()"]
    end
    
    subgraph API["Hugging Face Hub API"]
        HFFunc["hf_hub_download()"]
    end
    
    Script --> F1
    Script --> F2
    Script --> F3
    
    F1 --> HFFunc
    F2 --> HFFunc
    F3 --> HFFunc
    
    HFFunc -->|"Downloads to"| LocalDir["./pretrained_weights/"]
```

Each function:
1. Creates the target local directory if it doesn't exist
2. Iterates through required files for that component
3. Checks if the file already exists (skips if present)
4. Downloads missing files using `hf_hub_download()` with appropriate subfolder paths

**Sources:** [tools/download_weights.py:6-73]()

---

## Verification

After downloading weights, verify the setup by checking for these critical files:

```bash
# Check base model components (5 files)
ls pretrained_weights/sd-image-variations-diffusers/unet/
ls pretrained_weights/sd-image-variations-diffusers/image_encoder/

# Check VAE (2 files)
ls pretrained_weights/sd-vae-ft-mse/

# Check PersonaLive components (6 files)
ls pretrained_weights/personalive/
```

You should see:
- 5 files in sd-image-variations-diffusers (2 configs, 2 model bins, 1 index)
- 2 files in sd-vae-ft-mse (1 config, 1 model bin)
- 6 .pth files in personalive/

If any files are missing, re-run the download script. The script automatically skips existing files, so it's safe to run multiple times.

**Sources:** [README.md:66-94]()

---

## Troubleshooting

### Slow Hugging Face Download

If `hf_hub_download()` is slow or fails:
1. Use Method 2 (manual download) from alternative sources
2. Set environment variable `HF_ENDPOINT` to use mirrors
3. Download overnight during low-traffic periods

### File Corruption

If inference fails with loading errors:
1. Delete the corrupted file from `pretrained_weights/`
2. Re-run `python tools/download_weights.py` to re-download only missing files
3. Verify file sizes match expected values (UNet ~3.4GB, image_encoder ~1.7GB, VAE ~335MB)

### Missing TensorRT Engine

If you receive "TensorRT engine not found" when using `--acceleration tensorrt`:
1. The engine must be built locally - see [Acceleration and Optimization](#4.3)
2. Pre-downloaded engines from other machines will not work
3. Run `python torch2trt.py` to build the engine for your specific GPU

**Sources:** [README.md:147](), [tools/download_weights.py:17-18](), [tools/download_weights.py:37-38]()

---

## Next Steps

After completing weight setup:
1. Proceed to [Quick Start Guide](#2.3) to run your first inference
2. For optimization, see [Acceleration and Optimization](#4.3)
3. For web interface setup, see [Building and Deployment](#5.4)

**Sources:** [README.md:55-94]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- demo/driving_video.mp4
- demo/ref_image.png
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py

</details>



This guide walks through running your first PersonaLive inference in both offline and online modes. You will generate portrait animations from sample data to verify your installation is working correctly.

**Prerequisites:** Complete Installation and Model Weights Setup before proceeding.

---

## Inference Modes Overview

PersonaLive provides two operational modes:

| Mode | Script | Use Case | Interface |
|------|--------|----------|-----------|
| **Offline** | `inference_offline.py` | Batch video generation | Command line |
| **Online** | `inference_online.py` | Real-time webcam streaming | Web browser |

Both modes use the core `Pose2VideoPipeline` from [src/pipelines/pipeline_pose2vid.py]() but differ in optimization strategy and streaming behavior.

**Sources:** [README.md:96-159](), [inference_offline.py:1-268](), [inference_online.py:1-200]()

---

## Offline Inference Quick Start

Offline mode processes pre-recorded videos without real-time constraints. This is ideal for batch processing and quality evaluation.

### Basic Usage

Run the default configuration from the repository root:

```bash
python inference_offline.py
```

This executes with settings from `configs/prompts/personalive_offline.yaml` and processes test cases defined in that file.

**Sources:** [README.md:96-113](), [inference_offline.py:29-44]()

### Command Line Parameters

Override configuration settings with command-line arguments:

```bash
python inference_offline.py \
    -L 100 \
    --use_xformers True \
    --stream_gen True \
    --reference_image path/to/image.jpg \
    --driving_video path/to/video.mp4
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `-L` | int | 100 | Maximum frames to generate |
| `--use_xformers` | bool | True | Enable xformers memory-efficient attention |
| `--stream_gen` | bool | True | Enable streaming generation strategy (reduces VRAM) |
| `--reference_image` | str | '' | Path to reference portrait (overrides config) |
| `--driving_video` | str | '' | Path to driving video (overrides config) |

**Note for RTX 50-Series:** xformers is not yet compatible with Blackwell architecture. Disable with `--use_xformers False`.

**Sources:** [README.md:103-113](), [inference_offline.py:29-44]()

### Pipeline Selection

The script selects between two pipeline implementations based on the `--stream_gen` flag:

```mermaid
graph TB
    CLI[inference_offline.py]
    
    StreamFlag{stream_gen flag}
    
    Standard[Pose2VideoPipeline]
    Streaming[Pose2VideoPipeline_Stream]
    
    StandardDesc["Full-memory mode<br/>Processes entire video<br/>at once"]
    StreamingDesc["Memory-optimized<br/>Processes in windows<br/>12GB VRAM"]
    
    CLI --> StreamFlag
    StreamFlag -->|False| Standard
    StreamFlag -->|True| Streaming
    
    Standard --> StandardDesc
    Streaming --> StreamingDesc
```

**Diagram: Pipeline Selection Logic**

**Sources:** [inference_offline.py:141-156](), [src/pipelines/pipeline_pose2vid.py:38-699](), [src/pipelines/pipeline_pose2vid.py:701-962]()

### Output Structure

Generated videos are saved to `results/{date}--{name}/`:

```
results/
└── 20250101--personalive_offline/
    ├── concat_vid/
    │   └── source_driving.mp4    # 4-row comparison grid
    └── split_vid/
        └── source_driving.mp4    # Generated animation only
```

The 4-row grid shows: reference image, cropped face, original driving, and generated result.

**Sources:** [inference_offline.py:159-168](), [inference_offline.py:253-264]()

### Processing Flow

```mermaid
graph LR
    RefImg["Reference Image<br/>(ref_image_path)"]
    DrivVideo["Driving Video<br/>(pose_video_path)"]
    
    FaceMesh["mp.solutions.face_mesh<br/>FaceMesh"]
    CropFunc["crop_face()<br/>src/utils/util.py"]
    
    PoseEnc["pose_encoder<br/>MotionExtractor"]
    MotEnc["motion_encoder<br/>MotEncoder"]
    
    Pipeline["pipe(tgt_images,<br/>ref_image,<br/>dri_faces,<br/>ref_face_pil)"]
    
    Output["gen_video<br/>Tensor[b,c,f,h,w]"]
    SaveFunc["save_videos_grid()"]
    
    RefImg --> FaceMesh
    DrivVideo --> FaceMesh
    FaceMesh --> CropFunc
    
    CropFunc --> PoseEnc
    CropFunc --> MotEnc
    
    PoseEnc --> Pipeline
    MotEnc --> Pipeline
    
    Pipeline --> Output
    Output --> SaveFunc
```

**Diagram: Offline Processing Pipeline**

**Sources:** [inference_offline.py:138-140](), [inference_offline.py:203-250](), [src/utils/util.py:399-414]()

---

## Online Inference Quick Start

Online mode enables real-time streaming with webcam input through a web interface. This mode uses multiprocessing for low-latency interaction.

### Step 1: Build Frontend

Build the Svelte web interface:

```bash
# Install Node.js 18+ if not present
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
nvm install 18

# Build frontend
source web_start.sh
```

This script executes:
1. `cd webcam/frontend`
2. `npm install`
3. `npm run build`
4. Returns to repository root

**Sources:** [README.md:116-123](), [web_start.sh:1-10]()

### Step 2: Start Server

Launch the FastAPI server with acceleration option:

```bash
# Choose one acceleration mode:
python inference_online.py --acceleration none       # RTX 50-Series
python inference_online.py --acceleration xformers   # Memory-efficient
python inference_online.py --acceleration tensorrt   # ~2x speedup
```

| Acceleration | Requirements | Performance | Quality |
|--------------|--------------|-------------|---------|
| `none` | RTX 50-Series only | Baseline | Best |
| `xformers` | Any GPU | Memory-efficient | Best |
| `tensorrt` | TensorRT conversion | ~2x faster | Slight variations |

The server starts on port 7860 with WebSocket support.

**Sources:** [README.md:149-153](), [inference_online.py:1-200]()

### Step 3: Access Web Interface

Open browser to:
- `http://0.0.0.0:7860` (primary)
- `http://localhost:7860` (alternative)

**Usage Workflow:**

1. **Upload Reference Image** → Click upload button
2. **Fuse Reference** → Initialize reference attention
3. **Start Animation** → Enable webcam stream
4. **Adjust FPS** → Use slider to control driving frame rate

**Sources:** [README.md:153-159]()

### Server Architecture

```mermaid
graph TB
    Browser["Browser Client"]
    
    subgraph "FastAPI Server (inference_online.py)"
        WSEndpoint["WebSocket<br/>/api/ws/{user_id}"]
        UploadEndpoint["POST<br/>/api/upload_reference_image"]
        
        ConnMgr["ConnectionManager<br/>user_connections dict"]
        PredLoop["prediction_loop()<br/>Background Task"]
        
        InputQ["input_queue<br/>multiprocessing.Queue"]
        OutputQ["output_queue<br/>multiprocessing.Queue"]
        RefQ["reference_queue<br/>multiprocessing.Queue"]
    end
    
    subgraph "Worker Process (daemon=True)"
        Pipeline["Pipeline Class<br/>vid2vid.py or vid2vid_trt.py"]
        GenProc["generate_process()<br/>Inference Loop"]
    end
    
    Browser -->|WebSocket frames| WSEndpoint
    Browser -->|HTTP POST| UploadEndpoint
    
    WSEndpoint --> ConnMgr
    UploadEndpoint --> RefQ
    
    ConnMgr --> InputQ
    ConnMgr --> OutputQ
    
    PredLoop --> OutputQ
    PredLoop --> WSEndpoint
    
    InputQ --> GenProc
    RefQ --> GenProc
    GenProc --> Pipeline
    GenProc --> OutputQ
```

**Diagram: Online Server Architecture**

**Sources:** [inference_online.py:1-200]()

### Process Communication

The online system uses multiprocessing to isolate GPU operations:

```mermaid
graph LR
    Main["Main Process<br/>(FastAPI Server)"]
    Worker["Worker Process<br/>(daemon=True)"]
    
    MainRecv["receive_frame()<br/>WebSocket handler"]
    MainSend["prediction_loop()<br/>Result sender"]
    
    WorkerGen["generate_process()<br/>Inference loop"]
    
    InputQ["input_queue"]
    OutputQ["output_queue"]
    RefQ["reference_queue"]
    
    MainRecv -->|put| InputQ
    MainRecv -->|put| RefQ
    
    InputQ -->|get| WorkerGen
    RefQ -->|get| WorkerGen
    
    WorkerGen -->|put| OutputQ
    
    OutputQ -->|get| MainSend
    
    Main -->|spawn| Worker
```

**Diagram: Queue-Based Communication**

**Sources:** [inference_online.py:1-200]()

---

## TensorRT Acceleration (Optional)

For ~2x inference speedup, convert models to TensorRT engines:

```bash
# Install TensorRT dependencies
pip install -r requirements_trt.txt

# Convert models (takes ~20 minutes)
python torch2trt.py
```

**PyCUDA Installation Issues:** If wheel build fails:

```bash
# Install via conda instead
conda install -c conda-forge pycuda "numpy<2.0"

# Comment out pycuda line in requirements_trt.txt
# Then install remaining packages
pip install -r requirements_trt.txt
```

**Important Notes:**
- Builds device-specific `.engine` files in `pretrained_weights/tensorrt/`
- Provided H100 engines should be rebuilt locally for compatibility
- TensorRT may introduce slight quality variations
- Required only for `--acceleration tensorrt` mode

**Sources:** [README.md:125-148](), [torch2trt.py:1-500]()

---

## Verifying Output Quality

### Offline Mode Output

Check generated videos for:

| Quality Metric | Expected Behavior |
|----------------|-------------------|
| Identity preservation | Reference face maintained throughout |
| Motion transfer | Driving video motion accurately replicated |
| Temporal consistency | Smooth frame-to-frame transitions |
| Expression fidelity | Facial expressions and head poses matched |

View comparison grid: `results/{date}--{name}/concat_vid/{source}_{driving}.mp4`

**Sources:** [inference_offline.py:253-264](), [src/utils/util.py:268-290]()

### Online Mode Output

Real-time stream characteristics:

| Characteristic | Behavior |
|----------------|----------|
| Latency | 4-frame temporal window with adaptive stepping |
| Length | Infinite generation (no length limits) |
| Quality adaptation | Automatic adjustment based on motion magnitude |
| Reference updates | History keyframes when distance > 17.0 threshold |

Monitor in browser at `http://0.0.0.0:7860`

**Sources:** [src/pipelines/pipeline_pose2vid.py:414-437](), [src/pipelines/pipeline_pose2vid.py:747-962]()

---

## Common Issues

### Offline Inference

**Script fails to start:**
```
RuntimeError: Model weights not found
```
- Verify `pretrained_weights/` directory exists and contains required models
- Re-run `python tools/download_weights.py`
- Check paths in `configs/prompts/personalive_offline.yaml`

**CUDA out of memory:**
```
torch.cuda.OutOfMemoryError: CUDA out of memory
```
- Enable streaming: `--stream_gen True`
- Reduce video length: `-L 50`
- Use smaller batch size in config

**xformers crash on RTX 50-Series:**
```
RuntimeError: xformers not compatible
```
- Disable xformers: `--use_xformers False`
- This is expected on Blackwell architecture

**Sources:** [README.md:109-113](), [inference_offline.py:128-136]()

### Online Inference

**Frontend build fails:**
```
npm ERR! code ENOENT
```
- Install Node.js 18+: `nvm install 18`
- Navigate to `webcam/frontend/` before running npm commands
- Check `web_start.sh` executes without errors

**Port 7860 already in use:**
```
OSError: [Errno 48] Address already in use
```
- Check running processes: `lsof -i :7860`
- Kill existing process or modify port in `inference_online.py`

**WebSocket connection fails:**
```
WebSocket connection failed
```
- Try `http://localhost:7860` instead of `http://0.0.0.0:7860`
- Check firewall settings
- Ensure server is running: look for "Uvicorn running on..." message

**High latency:**
- Lower "Driving FPS" setting in WebUI
- Use TensorRT acceleration: `--acceleration tensorrt`
- Adjust multiplier in [webcam/util.py:73]()

**Sources:** [README.md:153-163](), [inference_online.py:1-200]()

### TensorRT Conversion

**PyCUDA build fails:**
```
Failed to build wheel for pycuda
```
- Install via conda: `conda install -c conda-forge pycuda "numpy<2.0"`
- Comment out pycuda in `requirements_trt.txt`

**Engine build takes too long:**
- Expected: ~20 minutes
- GPU must have CUDA support
- Monitor with: `nvidia-smi`

**Quality degradation:**
- TensorRT introduces slight variations (expected)
- For best quality, use `--acceleration xformers` instead
- Rebuild engines locally (provided H100 engines may not be optimal)

**Sources:** [README.md:125-148]()

---

## Next Steps

After completing this quick start:

1. **Experiment with your own data**: Replace reference images and driving videos
2. **Adjust configurations**: See [Configuration](#5) for parameter tuning
3. **Understand the architecture**: Review [System Architecture](#3) for implementation details
4. **Optimize for deployment**: See [TensorRT Optimization](#4.3) for production setup
5. **Extend functionality**: Review [Development Guide](#7) for customization

**Sources:** [README.md]()

---

# Page: System Architecture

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



## Purpose and Scope

This page provides a high-level overview of PersonaLive's system architecture, explaining how the major components interact to enable real-time, streamable portrait animation. The architecture follows a layered design that separates inference modes, processing orchestration, pipeline implementations, and model components.

For details on individual neural network components, see Model Components. For temporal processing strategies, see Temporal Processing. For motion guidance mechanisms, see Motion and Pose Guidance. For detailed pipeline internals, see Video-to-Video Pipeline and PersonaLive Wrappers.

## System Design Philosophy

PersonaLive implements a **dual-mode architecture** that supports both offline batch processing and online real-time streaming. The system follows a **layered component design** where each layer has clear responsibilities:

| Layer | Components | Responsibility |
|-------|-----------|----------------|
| **Entry Points** | `inference_offline.py`, `inference_online.py` | User-facing interfaces and configuration loading |
| **Wrapper Layer** | `PersonaLive`, `PersonaLiveTRT` | Model initialization, reference fusion, frame processing orchestration |
| **Pipeline Layer** | `Pose2VideoPipeline`, `Pose2VideoPipeline_Stream`, `Pipeline` | Temporal windowing, denoising loops, multiprocessing |
| **Model Layer** | VAE, UNets, Encoders, Guiders | Neural network inference |
| **Optimization Layer** | PyTorch, ONNX, TensorRT | Performance optimization strategies |

This architecture enables **progressive optimization**: users can start with pure PyTorch models and optionally convert to TensorRT for ~2x speedup without changing higher-level code.

Sources: [README.md:40-153](), [inference_offline.py:1-269](), [inference_online.py](), [src/wrapper.py:1-406]()

## High-Level System Architecture

The following diagram shows how the major system components interact across the full stack:

**Complete System Component Interaction**

```mermaid
graph TB
    subgraph "Entry Points"
        OfflineCLI["inference_offline.py<br/>Batch Processing"]
        OnlineServer["inference_online.py<br/>FastAPI Server"]
    end
    
    subgraph "Configuration Layer"
        OfflineConfig["personalive_offline.yaml<br/>Batch Settings"]
        OnlineConfig["personalive_online.yaml<br/>Streaming Settings"]
    end
    
    subgraph "Processing Orchestration"
        Wrapper["PersonaLive<br/>src/wrapper.py<br/>PyTorch Inference"]
        WrapperTRT["PersonaLiveTRT<br/>src/wrapper_trt.py<br/>TensorRT Inference"]
        
        subgraph "Pipeline Implementations"
            P2V["Pose2VideoPipeline<br/>Standard Generation"]
            P2VStream["Pose2VideoPipeline_Stream<br/>Memory Optimized"]
            VidPipeline["Pipeline<br/>webcam/vid2vid.py<br/>Multiprocess"]
            VidPipelineTRT["Pipeline<br/>webcam/vid2vid_trt.py<br/>TensorRT + Multiprocess"]
        end
    end
    
    subgraph "Model Components"
        VAE["AutoencoderKL<br/>Image ↔ Latent"]
        RefUNet["UNet2DConditionModel<br/>Reference Features"]
        DenUNet["UNet3DConditionModel<br/>Video Generation"]
        MotEnc["MotEncoder<br/>Facial Motion"]
        PoseGuide["PoseGuider<br/>Pose Conditioning"]
        PoseEnc["MotionExtractor<br/>3D Keypoints"]
        CLIP["CLIPVisionModel<br/>Image Semantics"]
    end
    
    subgraph "Optimization"
        PTWeights["PyTorch Weights<br/>pretrained_weights/personalive/"]
        ONNXModels["ONNX Models<br/>pretrained_weights/onnx/"]
        TRTEngines["TensorRT Engines<br/>pretrained_weights/tensorrt/"]
    end
    
    OfflineCLI --> OfflineConfig
    OnlineServer --> OnlineConfig
    
    OfflineConfig -->|stream_gen=False| P2V
    OfflineConfig -->|stream_gen=True| P2VStream
    OnlineConfig -->|acceleration=none/xformers| VidPipeline
    OnlineConfig -->|acceleration=tensorrt| VidPipelineTRT
    
    P2V --> Wrapper
    P2VStream --> Wrapper
    VidPipeline --> Wrapper
    VidPipelineTRT --> WrapperTRT
    
    Wrapper --> VAE
    Wrapper --> RefUNet
    Wrapper --> DenUNet
    Wrapper --> MotEnc
    Wrapper --> PoseGuide
    Wrapper --> PoseEnc
    Wrapper --> CLIP
    
    WrapperTRT --> VAE
    WrapperTRT --> MotEnc
    WrapperTRT --> PoseGuide
    WrapperTRT --> PoseEnc
    WrapperTRT --> CLIP
    WrapperTRT --> TRTEngines
    
    PTWeights --> RefUNet
    PTWeights --> DenUNet
    PTWeights --> MotEnc
    PTWeights --> PoseGuide
    PTWeights --> PoseEnc
    
    TRTEngines -.optimized from.-> PTWeights
    ONNXModels -.intermediate.-> TRTEngines
```

Sources: [inference_offline.py:1-269](), [inference_online.py](), [src/wrapper.py:29-406](), [src/wrapper_trt.py](), [src/pipelines/pipeline_pose2vid.py:38-963](), [webcam/vid2vid.py](), [webcam/vid2vid_trt.py]()

## Dual-Mode Architecture: Offline vs Online

PersonaLive provides two distinct operational modes that share the same model components but differ in their processing orchestration:

**Inference Mode Comparison**

| Aspect | Offline Mode | Online Mode |
|--------|--------------|-------------|
| **Entry Point** | `inference_offline.py` | `inference_online.py` |
| **Use Case** | Batch video generation | Real-time webcam streaming |
| **Pipeline** | `Pose2VideoPipeline` or `Pose2VideoPipeline_Stream` | `Pipeline` class (vid2vid.py) |
| **Processing** | Synchronous, full video | Asynchronous, frame-by-frame |
| **Memory Strategy** | Optional streaming (`stream_gen=True`) | Always streaming |
| **Multiprocessing** | No | Yes (daemon process) |
| **Output** | MP4 file | WebSocket stream |
| **Frame Processing** | Pre-cropped, batched | On-demand, queued |

**Offline Mode Architecture**

```mermaid
graph TB
    User["User"]
    CLI["inference_offline.py"]
    Config["personalive_offline.yaml"]
    
    subgraph "Pipeline Selection"
        StreamFlag{"stream_gen flag"}
        StandardPipe["Pose2VideoPipeline<br/>Full memory mode"]
        StreamPipe["Pose2VideoPipeline_Stream<br/>Decode on-the-fly"]
    end
    
    subgraph "Initialization"
        LoadModels["Load all models<br/>VAE, UNets, Encoders"]
        FuseRef["Fuse reference once<br/>ReferenceAttentionControl.update()"]
    end
    
    subgraph "Processing"
        CropFaces["Crop all faces<br/>MediaPipe face_mesh"]
        GenVideo["Generate full video<br/>Temporal windowing"]
        Decode["Decode latents<br/>VAE batch decode"]
    end
    
    Output["Save MP4 file<br/>results/"]
    
    User --> CLI
    CLI --> Config
    Config --> StreamFlag
    StreamFlag -->|False| StandardPipe
    StreamFlag -->|True| StreamPipe
    StandardPipe --> LoadModels
    StreamPipe --> LoadModels
    LoadModels --> FuseRef
    FuseRef --> CropFaces
    CropFaces --> GenVideo
    GenVideo --> Decode
    Decode --> Output
```

**Online Mode Architecture**

```mermaid
graph TB
    Browser["Web Browser"]
    FastAPI["FastAPI Server<br/>inference_online.py"]
    
    subgraph "Connection Management"
        WSEndpoint["WebSocket /api/ws/{user_id}"]
        ConnMgr["ConnectionManager<br/>Per-user queues"]
        PredLoop["prediction_loop()<br/>Background thread"]
    end
    
    subgraph "Pipeline Worker"
        PipeClass["Pipeline class<br/>vid2vid.py or vid2vid_trt.py"]
        GenProcess["generate_process()<br/>Daemon process"]
        
        subgraph "Model Initialization"
            WrapperInit["PersonaLive or PersonaLiveTRT<br/>src/wrapper.py or wrapper_trt.py"]
        end
    end
    
    subgraph "Processing Flow"
        InputQueue["input_queue<br/>Frame buffer"]
        ProcessFrame["process_input()<br/>Frame-by-frame inference"]
        OutputQueue["output_queue<br/>Result buffer"]
    end
    
    Browser <-->|WebSocket| WSEndpoint
    WSEndpoint --> ConnMgr
    ConnMgr <--> PredLoop
    PredLoop --> InputQueue
    InputQueue --> GenProcess
    GenProcess --> ProcessFrame
    ProcessFrame --> OutputQueue
    OutputQueue --> PredLoop
    PredLoop --> ConnMgr
    
    PipeClass -.creates.-> GenProcess
    GenProcess --> WrapperInit
    WrapperInit --> ProcessFrame
```

**Key Differences:**

1. **Reference Fusion**: Offline fuses once before processing; Online can update reference dynamically via HTTP endpoint
2. **Face Cropping**: Offline uses MediaPipe `face_mesh` for all frames upfront; Online uses 3D keypoint bounding boxes per frame
3. **Temporal Context**: Offline processes full windows; Online maintains sliding window state with `deque` structures
4. **Latency Optimization**: Offline optimizes for quality; Online optimizes for frame-to-frame latency with adaptive FPS

Sources: [inference_offline.py:46-269](), [inference_online.py](), [src/pipelines/pipeline_pose2vid.py:38-963](), [webcam/vid2vid.py](), [src/wrapper.py:29-406]()

## Wrapper vs Pipeline Design Pattern

PersonaLive uses a two-tier abstraction: **Wrappers** for model management and **Pipelines** for generation orchestration.

**Architecture Pattern**

```mermaid
graph TB
    subgraph "Wrapper Layer (Model Management)"
        PWrap["PersonaLive<br/>src/wrapper.py"]
        PWrapTRT["PersonaLiveTRT<br/>src/wrapper_trt.py"]
        
        subgraph "Responsibilities"
            Init["Model Initialization<br/>Load weights, set dtype"]
            RefFusion["Reference Fusion<br/>fuse_reference()"]
            FrameProc["Frame Processing<br/>process_input()"]
            StateManage["State Management<br/>reset(), motion_bank"]
        end
    end
    
    subgraph "Pipeline Layer (Generation Orchestration)"
        P2VPipe["Pose2VideoPipeline<br/>src/pipelines/pipeline_pose2vid.py"]
        P2VStream["Pose2VideoPipeline_Stream"]
        VidPipe["Pipeline<br/>webcam/vid2vid.py"]
        
        subgraph "Responsibilities"
            TempWindow["Temporal Windowing<br/>Sliding windows"]
            DenoiseLoop["Denoising Loop<br/>DDIM steps"]
            HistoryKF["History Keyframes<br/>Adaptive updates"]
            MultiProc["Multiprocessing<br/>Queue management"]
        end
    end
    
    PWrap --> Init
    PWrap --> RefFusion
    PWrap --> FrameProc
    PWrap --> StateManage
    PWrapTRT --> Init
    PWrapTRT --> RefFusion
    PWrapTRT --> FrameProc
    PWrapTRT --> StateManage
    
    P2VPipe --> TempWindow
    P2VPipe --> DenoiseLoop
    P2VPipe --> HistoryKF
    P2VStream --> TempWindow
    P2VStream --> DenoiseLoop
    P2VStream --> HistoryKF
    VidPipe --> MultiProc
    VidPipe --> RefFusion
    VidPipe --> FrameProc
    
    P2VPipe -.uses.-> PWrap
    VidPipe -.uses.-> PWrap
    VidPipe -.uses.-> PWrapTRT
```

**Wrapper Classes (`PersonaLive` and `PersonaLiveTRT`)**

The wrapper classes at [src/wrapper.py:29-406]() and [src/wrapper_trt.py]() handle model lifecycle:

| Method | Purpose | Key Operations |
|--------|---------|----------------|
| `__init__()` | Initialize all models | Load weights from config, set dtype, enable xformers |
| `fuse_reference()` | Process reference image | Encode CLIP features, VAE latents, initialize motion bank |
| `process_input()` | Process single frame batch | Extract pose/motion, run denoising, decode VAE, update state |
| `reset()` | Clear session state | Reset motion bank, clear attention cache, reset frame counter |

**Key State Variables** (maintained in wrappers):

- `motion_bank`: History of representative motion features (max 3-4 keyframes)
- `latents_pile`: Deque of overlapping latent windows
- `pose_pile`: Deque of pose conditioning features  
- `motion_pile`: Deque of motion embeddings
- `first_frame`: Boolean flag for initialization
- `count`: Frame counter for history keyframe logic

**Pipeline Classes**

Pipeline classes orchestrate higher-level generation logic:

| Pipeline Class | Location | Use Case | Key Features |
|---------------|----------|----------|--------------|
| `Pose2VideoPipeline` | [src/pipelines/pipeline_pose2vid.py:38-699]() | Offline batch | Full video generation, CFG support |
| `Pose2VideoPipeline_Stream` | [src/pipelines/pipeline_pose2vid.py:701-963]() | Offline streaming | On-the-fly decoding, memory efficient |
| `Pipeline` (PyTorch) | [webcam/vid2vid.py]() | Online streaming | Multiprocess, queue-based |
| `Pipeline` (TensorRT) | [webcam/vid2vid_trt.py]() | Online streaming optimized | TensorRT UNet, ~2x speedup |

**Design Rationale:**

This separation enables:
1. **Code Reuse**: Wrappers used by both offline and online modes
2. **Optimization Independence**: TensorRT wrapper only replaces UNet inference, keeping other logic identical
3. **State Encapsulation**: Wrappers maintain per-session state, pipelines remain stateless
4. **Testing**: Wrappers can be tested independently of pipeline orchestration

Sources: [src/wrapper.py:29-406](), [src/wrapper_trt.py](), [src/pipelines/pipeline_pose2vid.py:38-963](), [webcam/vid2vid.py](), [webcam/vid2vid_trt.py]()

## Model Component Stack

PersonaLive's neural architecture consists of multiple specialized models working in coordination. The following diagram shows the data flow through all model components:

**Model Component Data Flow**

```mermaid
graph TB
    subgraph "Inputs"
        RefImage["Reference Portrait<br/>PIL Image"]
        DrivingFrames["Driving Frames<br/>List[PIL Image]"]
    end
    
    subgraph "Feature Extraction"
        CLIP["CLIPVisionModelWithProjection<br/>transformers library<br/>pretrained_weights/sd-image-variations-diffusers/image_encoder/"]
        MotExtractor["MotionExtractor<br/>src/liveportrait/motion_extractor.py<br/>3D keypoint extraction"]
        FaceCrop["Face Cropping<br/>MediaPipe or bbox calculation"]
    end
    
    subgraph "Conditioning Encoders"
        MotEncoder["MotEncoder<br/>src/models/motion_encoder/encoder.py<br/>Facial appearance encoder"]
        PoseGuider["PoseGuider<br/>src/models/pose_guider.py<br/>Spatial pose conditioning"]
    end
    
    subgraph "Latent Encoding/Decoding"
        VAEEnc["VAE Encoder<br/>AutoencoderKL<br/>pretrained_weights/sd-vae-ft-mse/"]
        VAEDec["VAE Decoder<br/>AutoencoderKL"]
    end
    
    subgraph "Generation Core"
        RefUNet["UNet2DConditionModel<br/>src/models/unet_2d_condition.py<br/>Reference feature extraction"]
        DenUNet["UNet3DConditionModel<br/>src/models/unet_3d.py<br/>Video generation with temporal layers"]
        RefAttnCtrl["ReferenceAttentionControl<br/>src/models/mutual_self_attention.py<br/>Attention transfer mechanism"]
        Scheduler["DDIMScheduler<br/>src/scheduler/scheduler_ddim.py<br/>4-step denoising"]
    end
    
    subgraph "Outputs"
        GeneratedVideo["Generated Video<br/>Animated portrait"]
    end
    
    RefImage --> CLIP
    RefImage --> VAEEnc
    RefImage --> FaceCrop
    DrivingFrames --> MotExtractor
    DrivingFrames --> FaceCrop
    
    CLIP -->|image_embeds| DenUNet
    VAEEnc -->|ref_latents| RefUNet
    RefUNet --> RefAttnCtrl
    RefAttnCtrl -->|attention features| DenUNet
    
    MotExtractor -->|3D keypoints| PoseGuider
    FaceCrop -->|face patches| MotEncoder
    PoseGuider -->|pose_cond_fea| DenUNet
    MotEncoder -->|motion_hidden_states| DenUNet
    
    DenUNet -->|noisy latents| Scheduler
    Scheduler -->|denoised latents| DenUNet
    Scheduler -->|clean latents| VAEDec
    VAEDec --> GeneratedVideo
```

**Model Component Summary**

| Component | Class | File | Input Shape | Output Shape | Purpose |
|-----------|-------|------|-------------|--------------|---------|
| **CLIP Encoder** | `CLIPVisionModelWithProjection` | HF transformers | (B, 3, 224, 224) | (B, 768) | Semantic image understanding |
| **VAE Encoder** | `AutoencoderKL.encode()` | diffusers | (B, 3, H, W) | (B, 4, H//8, W//8) | Image → Latent |
| **VAE Decoder** | `AutoencoderKL.decode()` | diffusers | (B, 4, H//8, W//8) | (B, 3, H, W) | Latent → Image |
| **Reference UNet** | `UNet2DConditionModel` | [src/models/unet_2d_condition.py]() | (B, 4, H//8, W//8) | (B, 4, H//8, W//8) | Extract appearance features |
| **Denoising UNet** | `UNet3DConditionModel` | [src/models/unet_3d.py]() | (B, 4, F, H//8, W//8) | (B, 4, F, H//8, W//8) | Generate video latents |
| **Motion Encoder** | `MotEncoder` | [src/models/motion_encoder/encoder.py]() | (B, 3, F, 224, 224) | (B, F, 512, 1, 1) | Facial motion features |
| **Motion Extractor** | `MotionExtractor` | [src/liveportrait/motion_extractor.py]() | (B, 3, 256, 256) | (B, 21, 2) | 3D keypoints |
| **Pose Guider** | `PoseGuider` | [src/models/pose_guider.py]() | (B, 3, F, H, W) | (B, 320, F, H//8, W//8) | Pose conditioning |

**Key Interactions:**

1. **Reference Attention Transfer**: `RefUNet` extracts spatial features, `ReferenceAttentionControl` injects them into `DenUNet` self-attention layers
2. **Multi-Modal Conditioning**: `DenUNet` receives four conditioning signals: CLIP embeddings, reference attention, motion features, and pose features
3. **Temporal Consistency**: `UNet3DConditionModel` includes temporal attention layers that attend across frame dimension
4. **History Keyframe Mechanism**: When motion diverges (L2 distance > 17.0), a new frame is processed through `RefUNet` and added to attention cache

Sources: [src/wrapper.py:29-406](), [src/models/unet_3d.py](), [src/models/unet_2d_condition.py](), [src/models/motion_encoder/encoder.py](), [src/liveportrait/motion_extractor.py](), [src/models/pose_guider.py](), [src/models/mutual_self_attention.py]()

## Phase 1: Encoding and Preprocessing

### CLIP Image Embedding

At [src/pipelines/pipeline_pose2vid.py:479-493](), the reference image is processed through CLIP to obtain semantic embeddings:

1. Resize to 224x224 using `clip_image_processor` 
2. Encode using `image_encoder` to get `clip_image_embeds`
3. Add batch dimension: `image_prompt_embeds = clip_image_embeds.unsqueeze(1)`
4. Create unconditional embeddings (zero tensors) for classifier-free guidance
5. Concatenate: `[uncond_image_prompt_embeds, image_prompt_embeds]` if CFG enabled

### Reference Attention Control Initialization

[src/pipelines/pipeline_pose2vid.py:495-509]() creates two `ReferenceAttentionControl` instances:

```
reference_control_writer = ReferenceAttentionControl(
    self.reference_unet,
    mode="write",
    fusion_blocks="full",
)

reference_control_reader = ReferenceAttentionControl(
    self.denoising_unet,
    mode="read",
    fusion_blocks="full",
    cache_kv=temporal_kv_cache,
)
```

The writer captures attention features from `reference_unet`, while the reader injects them into `denoising_unet`. See [Reference Attention Control](#3.4) for details.

### Reference Latent Encoding

At [src/pipelines/pipeline_pose2vid.py:514-522](), the reference image is encoded to latent space:

1. Preprocess with `ref_image_processor` to target `height` and `width`
2. Encode: `ref_image_latents = self.vae.encode(ref_image_tensor).latent_dist.mean`
3. Scale by VAE factor: `ref_image_latents = ref_image_latents * 0.18215`

The result is a 4-channel latent tensor of shape `(1, 4, height//8, width//8)`.

### Latent Initialization with Temporal Padding

[src/pipelines/pipeline_pose2vid.py:524-535]() implements a sophisticated initialization strategy:

1. Calculate padding: `padding_num = (temporal_adaptive_step - 1) * temporal_window_size` (typically 12 frames)
2. Create initial noisy latents by adding noise at decreasing timesteps to the reference latent
3. Create repeated latents for the full sequence length including padding
4. Concatenate to form the initial `latents` tensor of shape `(1, 4, video_length+2*padding_num, H//8, W//8)`

This padding enables smooth temporal transitions at the sequence boundaries.

### Pose Keypoint Encoding

[src/pipelines/pipeline_pose2vid.py:537-557]() extracts and processes pose information:

1. Preprocess reference and target images to 256x256
2. Call `pose_encoder.interpolate_kps()` to generate interpolated keypoints including padding frames
3. Render keypoints as heatmaps using `draw_keypoints()` utility
4. Process through `pose_guider` in chunks of 256 frames to get spatial conditioning features

The output `pose_feas` has shape `(1, C, video_length+2*padding_num, H, W)`.

### Motion Feature Encoding

[src/pipelines/pipeline_pose2vid.py:559-588]() encodes facial motion:

1. Preprocess face images to 224x224, reshape to `(1, C, T, H, W)`
2. Process through `motion_encoder` in chunks to get `motion_hidden_states` of shape `(1, video_length, C)`
3. Encode reference face to get `neg_motion_hidden_states` for unconditional guidance
4. Interpolate between reference and first frame motion for padding frames at [src/pipelines/pipeline_pose2vid.py:585]()
5. Initialize `motion_bank` with reference motion for history keyframe tracking

Sources: [src/pipelines/pipeline_pose2vid.py:479-590]()

## Phase 2: Denoising Loop

### Reference Feature Writing

At [src/pipelines/pipeline_pose2vid.py:593-599](), the reference features are written once before the main loop:

```python
self.reference_unet(
    ref_image_latents.repeat((2 if do_classifier_free_guidance else 1), 1, 1, 1),
    torch.zeros((batch_size,), dtype=torch.float32, device=device),
    encoder_hidden_states=image_prompt_embeds,
    return_dict=False,
)
reference_control_reader.update(reference_control_writer)
```

This single forward pass through `reference_unet` captures attention features that will be reused throughout generation.

### Temporal Window Loop Structure

The main denoising loop at [src/pipelines/pipeline_pose2vid.py:601-680]() iterates over temporal windows:

**Window Calculation**

```
windows = video_length // temporal_window_size
total_iterations = windows + temporal_adaptive_step - 1

for i in range(total_iterations):
    l = i * temporal_window_size
    r = (i + temporal_adaptive_step) * temporal_window_size
```

With default parameters (`temporal_window_size=4`, `temporal_adaptive_step=4`):
- Each iteration processes 16 frames (4 windows × 4 frames)
- Windows advance by 4 frames per iteration
- This creates overlap that enables smooth transitions

### History Keyframe Mechanism

At [src/pipelines/pipeline_pose2vid.py:608-610](), the pipeline checks if motion has diverged significantly:

```python
if l > temporal_adaptive_step * temporal_window_size * 2 and motion_bank.shape[1] < 4:
    add_flag, motion_bank = self.calculate_dis(motion_bank, motion_hidden_state, threshold=17.)
```

The `calculate_dis` method at [src/pipelines/pipeline_pose2vid.py:414-437]() computes L2 distances between motion features and adds new keyframes to the bank if distance exceeds 17.0.

### Classifier-Free Guidance Preparation

[src/pipelines/pipeline_pose2vid.py:612-627]() duplicates conditioning tensors for CFG:

```python
motion_hidden_state = torch.cat([
    neg_motion_hidden_states.unsqueeze(1).expand_as(motion_hidden_state),
    motion_hidden_state,
], dim=0)

pose_fea = torch.cat([
    ref_pose_fea.expand_as(pose_fea),
    pose_fea,
], dim=0)
```

The unconditional branch uses reference motion and pose, while the conditional branch uses driving motion and pose.

### Inner Denoising Steps

The inner loop at [src/pipelines/pipeline_pose2vid.py:629-665]() performs the actual denoising:

**Denoising Step Flow**

```mermaid
graph LR
    SelectLatent["Select latent window<br/>latents[:,:,l:r,:,:]"]
    DuplicateCFG["Duplicate for CFG<br/>torch.cat([latent] * 2)"]
    PrepareTimestep["Prepare timestep tensor<br/>reversed(timesteps[j::jump])"]
    RunUNet["denoising_unet()<br/>with image_prompt_embeds,<br/>motion_hidden_state,<br/>pose_cond_fea"]
    SplitCFG["Split noise predictions<br/>noise_pred.chunk(2)"]
    ApplyCFG["Apply guidance<br/>uncond + scale * (cond - uncond)"]
    RearrangeNoise["Rearrange to 2D<br/>(b f) c h w"]
    SchedulerStep["scheduler.step()<br/>DDIM update"]
    RearrangeBack["Rearrange to 3D<br/>b c f h w"]
    ClipFirst["Use pred_original_sample<br/>for first window frames"]
    UpdateLatents["Update latents[:,:,l:r,:,:]"]
    
    SelectLatent --> DuplicateCFG
    DuplicateCFG --> PrepareTimestep
    PrepareTimestep --> RunUNet
    RunUNet --> SplitCFG
    SplitCFG --> ApplyCFG
    ApplyCFG --> RearrangeNoise
    RearrangeNoise --> SchedulerStep
    SchedulerStep --> RearrangeBack
    RearrangeBack --> ClipFirst
    ClipFirst --> UpdateLatents
```

Key aspects:
- Line 636-645: Forward pass through `denoising_unet` with all conditioning
- Line 647-651: CFG formula application
- Line 657-659: DDIM scheduler step
- Line 662-664: Uses `pred_original_sample` for first `temporal_window_size` frames to maintain temporal consistency

### History Keyframe Update

When `add_flag` is True (motion divergence detected), [src/pipelines/pipeline_pose2vid.py:668-678]() updates the reference features:

```python
if add_flag:
    reference_control_writer.clear()
    self.reference_unet(
        pred_original_sample[:,:,0].repeat((2 if do_classifier_free_guidance else 1), 1, 1, 1),
        torch.zeros((batch_size,), dtype=torch.float32, device=device),
        encoder_hidden_states=image_prompt_embeds,
        return_dict=False,
    )
    reference_control_reader.update_hkf(reference_control_writer)
```

This re-runs `reference_unet` on the first frame of the predicted clean sample and updates the history keyframe cache in the reader using `update_hkf()`.

Sources: [src/pipelines/pipeline_pose2vid.py:593-680]()

## Phase 3: Decoding and Output

### Latent Trimming

At [src/pipelines/pipeline_pose2vid.py:684](), padding frames are removed:

```python
latents = latents[:, :, padding_num:video_length+padding_num, :, :]
```

This extracts only the requested `video_length` frames, discarding the temporal padding used for smooth initialization.

### VAE Decoding

[src/pipelines/pipeline_pose2vid.py:686-690]() decodes latents to pixel space based on VAE type:

**Standard VAE Decoding** (`decode_latents` at [src/pipelines/pipeline_pose2vid.py:128-140]()):
1. Unscale latents: `latents = 1 / 0.18215 * latents`
2. Rearrange from 3D to 2D: `(b f) c h w`
3. Decode in chunks of 16 frames to avoid OOM
4. Rearrange back to 3D and normalize to [0, 1]

**SVD VAE Decoding** (`decode_latents_svd` at [src/pipelines/pipeline_pose2vid.py:142-162]()):
- Similar process but uses `vae.config.scaling_factor` and `vae.decode()` with temporal support

### Output Formatting

[src/pipelines/pipeline_pose2vid.py:692-699]() handles output format:

- If `output_type == "tensor"`: Convert numpy array to torch tensor
- Return `Pose2VideoPipelineOutput(videos=images)` dataclass if `return_dict=True`
- Otherwise return raw images array

The output shape is `(batch_size, channels, video_length, height, width)`.

Sources: [src/pipelines/pipeline_pose2vid.py:684-699](), [src/pipelines/pipeline_pose2vid.py:128-162]()

## Key Utility Methods

### Latent Preparation

The `prepare_latents` method at [src/pipelines/pipeline_pose2vid.py:185-219]() initializes random noise tensors:

- Shape: `(batch_size, num_channels_latents, video_length, H//8, W//8)`
- Scales by `scheduler.init_noise_sigma` for proper noise distribution
- Supports pre-initialized latents for specific use cases

### Extra Step Kwargs

`prepare_extra_step_kwargs` at [src/pipelines/pipeline_pose2vid.py:164-183]() inspects the scheduler's signature and prepares appropriate arguments:

- Checks if scheduler accepts `eta` parameter (DDIM-specific)
- Checks if scheduler accepts `generator` parameter
- Returns dict of valid kwargs for `scheduler.step()`

### Tensor Interpolation

`interpolate_tensors` at [src/pipelines/pipeline_pose2vid.py:396-412]() performs linear interpolation:

```python
def interpolate_tensors(self, a: torch.Tensor, b: torch.Tensor, num: int = 10) -> torch.Tensor:
    """
    Linear interpolation between tensors a and b.
    input shape: (B, 1, D1, D2, ...)
    output shape: (B, num, D1, D2, ...)
    """
```

Used at [src/pipelines/pipeline_pose2vid.py:585]() to smoothly interpolate motion features during temporal padding.

### Distance Calculation

`calculate_dis` at [src/pipelines/pipeline_pose2vid.py:414-437]() implements the history keyframe selection logic:

- Flattens motion tensors and computes pairwise L2 distances
- Identifies frames with minimum distance > threshold (17.0)
- Adds divergent frames to the motion bank
- Returns flag indicating whether bank was updated

Sources: [src/pipelines/pipeline_pose2vid.py:164-437]()

## Pipeline Configuration

The pipeline requires specific validation constraints enforced at [src/pipelines/pipeline_pose2vid.py:461-462]():

```python
assert num_inference_steps % temporal_adaptive_step == 0
assert video_length % temporal_window_size == 0
```

**Typical Configuration:**

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `num_inference_steps` | 4 | Minimal steps for real-time performance |
| `temporal_adaptive_step` | 4 | Must divide `num_inference_steps` |
| `temporal_window_size` | 4 | Must divide `video_length` |
| `timesteps` | [999, 666, 333, 0] | Fixed timestep schedule at line 472 |
| `guidance_scale` | 1.5-3.5 | Controls CFG strength |

The fixed timesteps and step length (333) are set at [src/pipelines/pipeline_pose2vid.py:472-473]().

Sources: [src/pipelines/pipeline_pose2vid.py:439-476]()

---

# Page: Model Components

# Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- src/wrapper.py
- src/wrapper_trt.py

</details>



This document provides a comprehensive reference for all neural network components in PersonaLive. It details the architecture, initialization, and configuration of each model module, including both foundation models adapted from Stable Diffusion and custom-trained PersonaLive components.

For information about how these components work together in the generation pipeline, see [Core Pipeline](#3.1). For configuration parameters that control model behavior, see [Inference Stage Configuration](#5.4). For optimization and deployment of these models, see [TensorRT Optimization](#4.3).

---

## Component Architecture Overview

PersonaLive's architecture consists of seven neural network components organized into three functional paths that converge at the core generation module. The system extends Stable Diffusion v1.5 with six custom-trained modules for portrait animation.

```mermaid
graph TB
    subgraph Foundation["Foundation Models (External)"]
        SD15["Stable Diffusion v1.5<br/>runwayml/sd-image-variations-diffusers"]
        SDVAE["VAE<br/>stabilityai/sd-vae-ft-mse"]
        CLIP["CLIP Image Encoder<br/>CLIPVisionModelWithProjection"]
    end
    
    subgraph CustomModels["PersonaLive Custom Models"]
        DenUNet["denoising_unet.pth<br/>UNet3DConditionModel"]
        RefUNet["reference_unet.pth<br/>UNet2DConditionModel"]
        MotEnc["motion_encoder.pth<br/>MotEncoder"]
        MotExt["motion_extractor.pth<br/>MotionExtractor"]
        PoseGuide["pose_guider.pth<br/>PoseGuider"]
        TempMod["temporal_module.pth<br/>Temporal Attention Layers"]
    end
    
    subgraph Paths["Processing Paths"]
        RefPath["Reference Path"]
        MotPath["Motion Path"]
        PosePath["Pose Path"]
        CoreGen["Core Generation"]
    end
    
    SD15 --> DenUNet
    SD15 --> RefUNet
    SDVAE --> CoreGen
    CLIP --> RefPath
    
    RefUNet --> RefPath
    MotEnc --> MotPath
    MotExt --> MotPath
    PoseGuide --> PosePath
    DenUNet --> CoreGen
    TempMod --> CoreGen
    
    RefPath --> CoreGen
    MotPath --> CoreGen
    PosePath --> CoreGen
```

**Sources:** [torch2trt.py:1-131](), [inference_offline.py:42-146](), [src/pipelines/pipeline_pose2vid.py:38-72]()

---

## Foundation Models

PersonaLive builds upon three external foundation models that provide the base capabilities for image encoding, latent space operations, and semantic understanding.

### VAE (Variational Autoencoder)

**Class:** `diffusers.AutoencoderKL`  
**Model Path:** `./pretrained_weights/sd-vae-ft-mse`  
**Type:** `stabilityai/sd-vae-ft-mse`

The VAE handles encoding images to latent space and decoding latents back to pixel space. It operates with a scaling factor of 0.18215 and downsamples spatial dimensions by a factor of 8 (determined by `2 ** (len(block_out_channels) - 1)`).

**Initialization:**
```python
# From inference_offline.py:52
vae = AutoencoderKL.from_pretrained(config.vae_path).to(device, dtype=weight_dtype)

# From torch2trt.py:72
vae = AutoencoderKL.from_pretrained(cfg.vae_model_path).to(device=device, dtype=dtype)
```

**Key Operations:**
- **Encoding:** [src/pipelines/pipeline_pose2vid.py:521-522]() - Converts reference image to latent representation
- **Decoding:** [src/pipelines/pipeline_pose2vid.py:128-140]() - Converts latents back to images in chunks to manage memory

**Configuration:** The VAE scale factor affects all spatial dimension calculations throughout the pipeline [src/pipelines/pipeline_pose2vid.py:73]().

**Sources:** [inference_offline.py:52](), [torch2trt.py:72](), [src/pipelines/pipeline_pose2vid.py:73-82](), [configs/prompts/personalive_offline.yaml:3](), [configs/prompts/personalive_online.yaml:12]()

### CLIP Image Encoder

**Class:** `transformers.CLIPVisionModelWithProjection`  
**Model Path:** `./pretrained_weights/sd-image-variations-diffusers/image_encoder`

The CLIP image encoder generates semantic embeddings from the reference portrait. These embeddings provide high-level appearance information that guides the generation process.

**Initialization:**
```python
# From inference_offline.py:72-74
image_enc = CLIPVisionModelWithProjection.from_pretrained(
    config.image_encoder_path
).to(dtype=weight_dtype, device=device)
```

**Usage:** Processes 224×224 reference images to create `image_prompt_embeds` [src/pipelines/pipeline_pose2vid.py:480-486]().

**Sources:** [inference_offline.py:72-74](), [src/pipelines/pipeline_pose2vid.py:480-486](), [configs/prompts/personalive_offline.yaml:2](), [configs/prompts/personalive_online.yaml:13]()

### Stable Diffusion Base UNet

**Path:** `./pretrained_weights/sd-image-variations-diffusers`  
**Source:** `runwayml/stable-diffusion-v1-5` with image variations

Both the reference UNet and denoising UNet are initialized from this Stable Diffusion checkpoint before loading PersonaLive-specific weights. The base architecture provides the fundamental diffusion capabilities.

**Sources:** [configs/prompts/personalive_offline.yaml:1](), [configs/prompts/personalive_online.yaml:14]()

---

## PersonaLive Custom Models

PersonaLive adds six custom-trained components that extend the base Stable Diffusion architecture for controllable portrait video generation.

### Denoising UNet

**Class:** `src.models.unet_3d.UNet3DConditionModel`  
**Weight Path:** `./pretrained_weights/personalive/denoising_unet.pth`  
**Base Architecture:** Extended from Stable Diffusion 2D UNet

The denoising UNet is the primary generator that performs iterative denoising in latent space. It extends the 2D Stable Diffusion UNet with 3D temporal convolutions and motion modules.

#### Architecture Extensions

The UNet is loaded with additional kwargs that enable video generation capabilities:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `use_inflated_groupnorm` | `true` | Extends GroupNorm to handle temporal dimension |
| `use_motion_module` | `true` | Enables motion modeling across frames |
| `motion_module_resolutions` | `[1, 2, 4, 8]` | Applies motion modules at multiple spatial scales |
| `motion_module_mid_block` | `true` | Adds motion module to UNet bottleneck |
| `use_temporal_module` | `true` | Enables temporal attention for consistency |

**Initialization:**
```python
# From inference_offline.py:61-66
denoising_unet = UNet3DConditionModel.from_pretrained_2d(
    config.pretrained_base_model_path,
    "",
    subfolder="unet",
    unet_additional_kwargs=infer_config.unet_additional_kwargs,
).to(dtype=weight_dtype, device=device)
```

**Weight Loading Strategy:**
The denoising UNet loads weights in two stages with `strict=False`, allowing new parameters to be added:

1. **Base denoising weights:** [inference_offline.py:85-87]()
2. **Temporal module weights:** [inference_offline.py:109-115]() - Adds temporal attention layers

This two-stage loading enables the model to extend 2D Stable Diffusion with temporal capabilities while preserving learned spatial features.

**Forward Pass:** Receives multiple conditioning inputs:
- Noisy latents and timesteps
- Image prompt embeddings from CLIP
- Motion hidden states from motion encoder
- Pose conditioning features from pose guider

**Sources:** [inference_offline.py:61-66, 85-87, 109-115](), [torch2trt.py:53-69](), [src/pipelines/pipeline_pose2vid.py:636-645](), [configs/inference/inference_stage3.yaml:1-35]()

### Reference UNet

**Class:** `src.models.unet_2d_condition.UNet2DConditionModel`  
**Weight Path:** `./pretrained_weights/personalive/reference_unet.pth`  
**Base Architecture:** Standard 2D Stable Diffusion UNet

The reference UNet processes the reference portrait to extract appearance features that maintain identity consistency throughout generation. Unlike the denoising UNet, it remains 2D and runs only once per session.

**Initialization:**
```python
# From inference_offline.py:57-60
reference_unet = UNet2DConditionModel.from_pretrained(
    config.pretrained_base_model_path,
    subfolder="unet",
).to(device=device, dtype=weight_dtype)
```

**Weight Loading:**
```python
# From inference_offline.py:88-94
reference_unet.load_state_dict(
    torch.load(
        config.denoising_unet_path.replace('denoising_unet', 'reference_unet'),
        map_location="cpu",
    ),
    strict=True,
)
```

**Execution Pattern:** The reference UNet is executed once at the start of generation [src/pipelines/pipeline_pose2vid.py:593-599](). Its intermediate attention states are captured by `ReferenceAttentionControl` in "write" mode and injected into the denoising UNet during generation. For details on this mechanism, see [Reference Attention Control](#3.4).

**Sources:** [inference_offline.py:57-60, 88-94](), [src/pipelines/pipeline_pose2vid.py:495-501, 593-599]()

### Motion Encoder

**Class:** `src.models.motion_encoder.encoder.MotEncoder`  
**Weight Path:** `./pretrained_weights/personalive/motion_encoder.pth`

The motion encoder processes cropped face images to extract facial expression and motion features. It generates per-frame embeddings that capture subtle facial movements.

**Initialization:**
```python
# From inference_offline.py:68
motion_encoder = MotEncoder().to(dtype=weight_dtype, device=device).eval()

# From torch2trt.py:47-51
motion_encoder = MotEncoder().to(dtype=dtype, device=device).eval()
motion_encoder.set_attn_processor(AttnProcessor())
motion_encoder_state_dict = torch.load(cfg.motion_encoder_path, map_location="cpu")
motion_encoder.load_state_dict(motion_encoder_state_dict)
```

**Input Processing:** Receives cropped face images at 224×224 resolution [src/pipelines/pipeline_pose2vid.py:560-572](). The face cropping is performed using MediaPipe face mesh detection.

**Output:** Produces motion hidden states with shape `(batch, num_frames, channels, spatial, spatial)` that are passed to the denoising UNet as conditioning [src/pipelines/pipeline_pose2vid.py:572]().

**Attention Processor:** Set to use standard `AttnProcessor()` rather than memory-efficient attention variants [torch2trt.py:48]().

**Sources:** [inference_offline.py:68, 95-101](), [torch2trt.py:47-51](), [src/pipelines/pipeline_pose2vid.py:560-577](), [configs/prompts/personalive_online.yaml:19]()

### Motion Extractor (Pose Encoder)

**Class:** `src.liveportrait.motion_extractor.MotionExtractor`  
**Weight Path:** `./pretrained_weights/personalive/motion_extractor.pth`  
**Parameters:** `num_kp=21` (21 facial keypoints)

The motion extractor analyzes face images to extract 21 3D facial keypoints. It provides geometric understanding of facial structure and motion.

**Initialization:**
```python
# From inference_offline.py:70
pose_encoder = MotionExtractor(num_kp=21).to(device=device, dtype=weight_dtype).eval()

# Loading weights
# From inference_offline.py:116-122
pose_encoder.load_state_dict(
    torch.load(
        config.denoising_unet_path.replace('denoising_unet', 'motion_extractor'),
        map_location="cpu",
    ),
    strict=False,
)
```

**Keypoint Interpolation:** The motion extractor includes an `interpolate_kps` method that generates smooth keypoint transitions between reference and target poses [src/pipelines/pipeline_pose2vid.py:548](). This enables smooth animation initialization.

**Usage in Pipeline:**
1. Extract keypoints from reference and target images
2. Interpolate keypoints for transition frames
3. Visualize keypoints using `draw_keypoints` utility
4. Pass keypoint visualization to pose guider

**Sources:** [inference_offline.py:70, 116-122](), [src/pipelines/pipeline_pose2vid.py:538-557](), [configs/prompts/personalive_online.yaml:21]()

### Pose Guider

**Class:** `src.models.pose_guider.PoseGuider`  
**Weight Path:** `./pretrained_weights/personalive/pose_guider.pth`

The pose guider converts keypoint visualizations into conditioning features that guide the denoising process. It processes rendered keypoint images to extract pose-aware features.

**Initialization:**
```python
# From torch2trt.py:42-45
pose_guider = PoseGuider().to(device=device, dtype=dtype)
pose_guider_state_dict = torch.load(cfg.pose_guider_path, map_location="cpu")
pose_guider.load_state_dict(pose_guider_state_dict)
```

**Input Processing:** Receives keypoint visualizations with shape `(batch, channels, frames, height, width)` where keypoints are rendered as visual markers [src/pipelines/pipeline_pose2vid.py:549-557]().

**Output:** Generates `pose_feas` (pose features) that are passed to the denoising UNet via the `pose_cond_fea` parameter [src/pipelines/pipeline_pose2vid.py:643]().

**Batch Processing:** For long sequences, pose features are computed in chunks of 256 frames to manage memory [src/pipelines/pipeline_pose2vid.py:554-557]().

**Sources:** [inference_offline.py:69, 102-108](), [torch2trt.py:42-45](), [src/pipelines/pipeline_pose2vid.py:549-557, 643](), [configs/prompts/personalive_online.yaml:18]()

### Temporal Module

**Weight Path:** `./pretrained_weights/personalive/temporal_module.pth`  
**Type:** Temporal attention layers added to denoising UNet  
**Architecture:** Vanilla temporal self-attention blocks

The temporal module is not a standalone component but rather a set of attention layers that are loaded into the denoising UNet. It ensures temporal consistency across video frames.

#### Architecture Configuration

From [configs/inference/inference_stage3.yaml:25-35]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temporal_module_type` | `Vanilla` | Standard temporal attention |
| `num_attention_heads` | `8` | Multi-head attention |
| `num_transformer_block` | `1` | Single transformer per layer |
| `attention_block_types` | `[Temporal_Self, Temporal_Self]` | Self-attention across time |
| `temporal_position_encoding` | `true` | Position-aware temporal modeling |
| `temporal_position_encoding_max_len` | `32` | Max sequence length for positional encoding |

**Loading Strategy:**
```python
# From inference_offline.py:109-115
denoising_unet.load_state_dict(
    torch.load(
        config.denoising_unet_path.replace('denoising_unet', 'temporal_module'),
        map_location="cpu",
    ),
    strict=False,
)
```

The `strict=False` parameter allows the temporal module weights to add new parameters to the denoising UNet without requiring exact key matching. This enables extending the 2D UNet with temporal capabilities.

**Sources:** [inference_offline.py:109-115](), [torch2trt.py:63-69](), [configs/inference/inference_stage3.yaml:25-35](), [configs/prompts/personalive_online.yaml:20]()

---

## Component Data Flow

The following diagram illustrates how data flows through all model components during a single generation step:

```mermaid
graph TB
    subgraph Inputs["Input Data"]
        RefImg["Reference Image<br/>PIL Image"]
        DriVid["Driving Video Frames<br/>List[PIL Image]"]
        RefFace["Reference Face Crop<br/>224x224"]
        DriFaces["Driving Face Crops<br/>224x224 each"]
    end
    
    subgraph Encoders["Encoding Stage"]
        CLIP["CLIPVisionModelWithProjection<br/>encode()"]
        VAEEnc["VAE<br/>encode()"]
        MotExt["MotionExtractor<br/>interpolate_kps()"]
    end
    
    subgraph FeatureGen["Feature Generation"]
        PoseGuide["PoseGuider<br/>forward()"]
        MotEnc["MotEncoder<br/>forward()"]
        RefUNet["Reference UNet<br/>forward()"]
    end
    
    subgraph Generation["Denoising Loop"]
        DenUNet["Denoising UNet<br/>forward()"]
        Sched["DDIMScheduler<br/>step()"]
    end
    
    subgraph Decode["Decoding Stage"]
        VAEDec["VAE<br/>decode()"]
        Output["Generated Video<br/>torch.Tensor"]
    end
    
    RefImg --> CLIP
    RefImg --> VAEEnc
    RefImg --> MotExt
    DriVid --> MotExt
    
    CLIP --> DenUNet
    VAEEnc --> DenUNet
    
    MotExt --> PoseGuide
    RefFace --> MotEnc
    DriFaces --> MotEnc
    
    PoseGuide --> DenUNet
    MotEnc --> DenUNet
    
    RefImg --> RefUNet
    RefUNet --> DenUNet
    
    DenUNet --> Sched
    Sched --> DenUNet
    Sched --> VAEDec
    VAEDec --> Output
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:440-699]()

---

## Model Weight Organization

All PersonaLive model weights are stored in the `pretrained_weights/` directory with a specific organization:

```
pretrained_weights/
├── sd-image-variations-diffusers/     # Foundation models
│   ├── unet/                          # Base UNet weights
│   └── image_encoder/                 # CLIP encoder
├── sd-vae-ft-mse/                     # VAE weights
└── personalive/                       # Custom trained models
    ├── denoising_unet.pth             # Main generator
    ├── reference_unet.pth             # Reference processor
    ├── motion_encoder.pth             # Motion features
    ├── motion_extractor.pth           # Keypoint extraction
    ├── pose_guider.pth                # Pose conditioning
    └── temporal_module.pth            # Temporal consistency
```

### Weight Loading Pattern

PersonaLive uses a consistent pattern for loading weights with path substitution:

```python
# Base path for all PersonaLive models
base_path = config.denoising_unet_path  # "./pretrained_weights/personalive/denoising_unet.pth"

# Load other models by replacing the filename
reference_unet_path = base_path.replace('denoising_unet', 'reference_unet')
motion_encoder_path = base_path.replace('denoising_unet', 'motion_encoder')
pose_guider_path = base_path.replace('denoising_unet', 'pose_guider')
temporal_module_path = base_path.replace('denoising_unet', 'temporal_module')
motion_extractor_path = base_path.replace('denoising_unet', 'motion_extractor')
```

This pattern is used consistently in [inference_offline.py:85-122]() and allows for easy reconfiguration of weight paths.

**Sources:** [configs/prompts/personalive_offline.yaml:1-7](), [configs/prompts/personalive_online.yaml:12-21](), [inference_offline.py:85-122]()

---

## Memory-Efficient Attention

PersonaLive uses XFormers for memory-efficient attention on both the reference UNet and denoising UNet to reduce VRAM usage during inference.

**Enabling XFormers:**
```python
# From inference_offline.py:124-130
if is_xformers_available():
    reference_unet.enable_xformers_memory_efficient_attention()
    denoising_unet.enable_xformers_memory_efficient_attention()
else:
    raise ValueError(
        "xformers is not available. Make sure it is installed correctly"
    )
```

**Attention Processor Configuration:**
- Motion encoder uses standard `AttnProcessor()` [torch2trt.py:48]()
- Reference and denoising UNets use XFormers when available
- For TensorRT conversion, models are set to use standard processors [torch2trt.py:70]()

**Sources:** [inference_offline.py:124-130](), [torch2trt.py:48, 70]()

---

## Component Initialization Summary

The following table summarizes the initialization parameters and requirements for each component:

| Component | Class | Device | Dtype | Eval Mode | XFormers | Weight Loading |
|-----------|-------|--------|-------|-----------|----------|----------------|
| VAE | `AutoencoderKL` | GPU/CPU | FP16/FP32 | No | No | `from_pretrained()` |
| CLIP Encoder | `CLIPVisionModelWithProjection` | GPU/CPU | FP16/FP32 | No | No | `from_pretrained()` |
| Reference UNet | `UNet2DConditionModel` | GPU/CPU | FP16/FP32 | No | Yes | `load_state_dict()` strict |
| Denoising UNet | `UNet3DConditionModel` | GPU/CPU | FP16/FP32 | No | Yes | Two-stage, strict=False |
| Motion Encoder | `MotEncoder` | GPU/CPU | FP16/FP32 | Yes | No | `load_state_dict()` strict |
| Motion Extractor | `MotionExtractor` | GPU/CPU | FP16/FP32 | Yes | No | `load_state_dict()` strict=False |
| Pose Guider | `PoseGuider` | GPU/CPU | FP16/FP32 | No | No | `load_state_dict()` strict |

**Notes:**
- Motion encoder and motion extractor are set to `.eval()` mode as they do not require training-specific behavior
- Denoising UNet uses two-stage loading to add temporal module parameters
- XFormers is required for the UNets to achieve acceptable memory usage

**Sources:** [inference_offline.py:52-130](), [torch2trt.py:42-73]()

---

## TensorRT Optimization

For online/real-time inference, PersonaLive components can be converted to TensorRT engines. This process combines multiple components into a single optimized execution unit.

### Unified Model for TensorRT

The `unet_work` wrapper in [src/modeling/framed_models.py]() combines several components into a single forward pass:

```mermaid
graph LR
    Input["Input Tensors"] --> UnetWork["unet_work<br/>Combined Forward Pass"]
    
    subgraph Components["Wrapped Components"]
        PG["pose_guider"]
        ME["motion_encoder"]
        DU["denoising_unet"]
        VAE["vae"]
        SCH["scheduler"]
    end
    
    UnetWork --> PG
    UnetWork --> ME
    UnetWork --> DU
    UnetWork --> VAE
    UnetWork --> SCH
    
    PG --> Output["Decoded Images"]
    ME --> Output
    DU --> Output
    VAE --> Output
    SCH --> Output
```

**Conversion Process:**
1. Load all PyTorch models [torch2trt.py:42-76]()
2. Wrap components in `unet_work` [torch2trt.py:80-87]()
3. Export to ONNX format [torch2trt.py:93-103]()
4. Optimize ONNX model [torch2trt.py:118-121]()
5. Build TensorRT engine with FP16 precision [torch2trt.py:123-129]()

The reference UNet is **not included** in the TensorRT conversion as it runs only once and its attention states are cached.

For detailed information about the optimization process, see [TensorRT Optimization](#4.3).

**Sources:** [torch2trt.py:1-131](), [src/modeling/framed_models.py]()

---

# Page: Temporal Processing

# Temporal Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



## Purpose and Scope

This page documents how PersonaLive handles temporal consistency across video frames to enable infinite-length portrait animation. It covers the windowed processing strategy, motion tracking mechanisms, history keyframe updates, and the temporal module architecture that allows the system to generate arbitrarily long videos while maintaining visual coherence.

For information about the overall pipeline orchestration, see [Core Pipeline](#3.1). For details on the reference attention mechanism that works in tandem with temporal processing, see [Reference Attention Control](#3.4). For configuration parameters, see [Online Mode Configuration](#5.3) and [Inference Stage Configuration](#5.4).

---

## Temporal Processing Strategy Overview

PersonaLive employs two temporal processing strategies depending on the inference mode:

1. **Standard Pipeline (`Pose2VideoPipeline`)**: Processes entire videos with overlapping temporal windows for batch generation. Windows overlap during denoising but produce non-overlapping output frames.

2. **Streaming Pipeline (`Pose2VideoPipeline_Stream`)**: Processes videos incrementally, maintaining state between windows for real-time generation with minimal memory overhead.

Both strategies enable infinite-length video generation by processing frames in fixed-size temporal windows while maintaining consistency through shared reference attention and motion tracking.

```mermaid
graph TB
    subgraph "Temporal Window Strategy"
        Input["Video Length<br/>(arbitrary)"]
        Window["Window Size = 4 frames"]
        Step["Adaptive Step = 4 frames"]
        Windows["Total Windows<br/>=video_length/window_size"]
        Padding["Padding Frames<br/>=(adaptive_step-1)*window_size"]
    end
    
    subgraph "Processing Loop"
        Init["Initialize Latents<br/>with Padding"]
        Loop["For i in range(windows+adaptive_step-1)"]
        Extract["Extract Window<br/>frames[i*4:(i+4)*4]"]
        Denoise["Denoising Steps<br/>(4 steps per window)"]
        Update["Update Latents<br/>in Window"]
    end
    
    subgraph "History Keyframe Mechanism"
        Motion["Motion Bank<br/>(reference motion)"]
        Check["Check Distance<br/>threshold=17.0"]
        AddKeyframe["Add History Keyframe<br/>if motion diverges"]
        UpdateRef["Update Reference<br/>Attention"]
    end
    
    Input --> Window
    Window --> Windows
    Step --> Padding
    Padding --> Init
    Windows --> Loop
    Loop --> Extract
    Extract --> Denoise
    Denoise --> Update
    Update --> Check
    Check -->|"distance > 17.0"| AddKeyframe
    AddKeyframe --> UpdateRef
    Check -->|"distance <= 17.0"| Loop

    style Window fill:#f9f9f9
    style Step fill:#f9f9f9
    style Denoise fill:#e8e8e8
    style Check fill:#e8e8e8
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:455-475](), [src/pipelines/pipeline_pose2vid.py:601-680]()

---

## Configuration Parameters

The temporal processing behavior is controlled by three primary parameters defined in the configuration files:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `temporal_window_size` | 4 | Number of frames processed in each window |
| `temporal_adaptive_step` | 4 | Number of windows to step forward (stride) |
| `num_inference_steps` | 4 | Number of denoising steps per window |
| `temporal_kv_cache` | true | Whether to cache key-value pairs across windows |

These parameters must satisfy two constraints enforced at [src/pipelines/pipeline_pose2vid.py:461-462]():
- `num_inference_steps % temporal_adaptive_step == 0`
- `video_length % temporal_window_size == 0`

**Sources:** [configs/prompts/personalive_online.yaml:6-8](), [src/pipelines/pipeline_pose2vid.py:455-462]()

---

## Windowed Processing Architecture

### Window Calculation and Padding

The system calculates the number of processing windows and adds padding frames for smooth initialization:

```mermaid
graph LR
    subgraph "Window Calculation"
        VL["video_length"]
        WS["window_size=4"]
        AS["adaptive_step=4"]
        Windows["windows=video_length/4"]
        PadNum["padding_num<br/>=(4-1)*4=12"]
        TotalIter["iterations<br/>=windows+3"]
    end
    
    VL --> Windows
    WS --> Windows
    AS --> PadNum
    Windows --> TotalIter
    PadNum --> TotalIter
    
    subgraph "Example: 16 frame video"
        Ex1["video_length=16"]
        Ex2["windows=4"]
        Ex3["padding_num=12"]
        Ex4["total_iterations=7"]
        Ex5["padded_length=28"]
    end
    
    Ex1 --> Ex2
    Ex2 --> Ex4
    Ex3 --> Ex4
    Ex3 --> Ex5
```

The padding calculation at [src/pipelines/pipeline_pose2vid.py:525]() is:
```
padding_num = (temporal_adaptive_step - 1) * temporal_window_size
            = (4 - 1) * 4 = 12 frames
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:474-475](), [src/pipelines/pipeline_pose2vid.py:525]()

### Main Processing Loop

The denoising loop processes windows iteratively with overlapping coverage:

```mermaid
graph TB
    Start["Start Loop<br/>i=0 to windows+adaptive_step-1"]
    CalcRange["Calculate Range<br/>l=i*window_size<br/>r=(i+adaptive_step)*window_size"]
    ExtractMotion["Extract Motion & Pose<br/>motion_hidden_states[l:r]<br/>pose_feas[l:r]"]
    CheckBank["Check Motion Bank<br/>if l>24 and bank_size<4"]
    CalcDist["Calculate Distance<br/>threshold=17.0"]
    DenoisingSteps["Denoising Steps<br/>j=0 to jump-1"]
    ExtractLatent["Extract Latent Window<br/>latents[:,:,l:r,:,:]"]
    UNetForward["Denoising UNet Forward<br/>with reference attention"]
    SchedulerStep["Scheduler Step<br/>update latents"]
    UpdateLatents["Update latents[:,:,l:r,:,:]"]
    UpdateKeyframe["Update History Keyframe<br/>if add_flag=True"]
    NextWindow["Next Window<br/>i++"]
    
    Start --> CalcRange
    CalcRange --> ExtractMotion
    ExtractMotion --> CheckBank
    CheckBank --> CalcDist
    CalcDist --> DenoisingSteps
    DenoisingSteps --> ExtractLatent
    ExtractLatent --> UNetForward
    UNetForward --> SchedulerStep
    SchedulerStep --> UpdateLatents
    UpdateLatents --> UpdateKeyframe
    UpdateKeyframe --> NextWindow
    NextWindow --> Start

    style DenoisingSteps fill:#e8e8e8
    style UNetForward fill:#e8e8e8
    style UpdateKeyframe fill:#f9f9f9
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:601-680]()

### Window Indexing Logic

At each iteration `i`, the standard pipeline processes frames from index `l` to `r`:

```
l = i * temporal_window_size        # Start index
r = (i + temporal_adaptive_step) * temporal_window_size  # End index
```

For `window_size=4` and `adaptive_step=4`:

| Iteration | Start (l) | End (r) | Window Size | Overlap with Previous |
|-----------|-----------|---------|-------------|----------------------|
| 0 | 0 | 16 | 16 frames | N/A |
| 1 | 4 | 20 | 16 frames | 12 frames (indices 4-15) |
| 2 | 8 | 24 | 16 frames | 12 frames (indices 8-19) |
| 3 | 12 | 28 | 16 frames | 12 frames (indices 12-23) |

This creates a **sliding window with 12-frame overlap** during denoising. However, the output extraction strategy at [src/pipelines/pipeline_pose2vid.py:662-665]() ensures that only the first `temporal_window_size` (4) frames from each window contribute to the final video, resulting in **non-overlapping output**.

**Sources:** [src/pipelines/pipeline_pose2vid.py:602-606](), [src/pipelines/pipeline_pose2vid.py:662-665]()

---

## Latent Initialization and Interpolation

### Initial Latent Construction

The system initializes latents with padding frames that smoothly transition from the reference image to the video content:

```mermaid
graph TB
    subgraph "Latent Initialization Process"
        RefLatent["Reference Image Latent<br/>ref_image_latents<br/>(b,4,h,w)"]
        PadLatents["Padding Latents<br/>repeat ref_latent 12 times<br/>(b,4,12,h,w)"]
        VideoLatents["Video Latents<br/>repeat ref_latent video_length times<br/>(b,4,video_length,h,w)"]
        AddNoisePad["Add Noise to Padding<br/>timesteps=[999,999,999,999,<br/>666,666,666,666,<br/>333,333,333,333]"]
        AddNoiseVideo["Add Noise to Video<br/>timestep=999 for all frames"]
        Concat["Concatenate<br/>(b,4,12+video_length,h,w)"]
    end
    
    RefLatent --> PadLatents
    RefLatent --> VideoLatents
    PadLatents --> AddNoisePad
    VideoLatents --> AddNoiseVideo
    AddNoisePad --> Concat
    AddNoiseVideo --> Concat
    
    style RefLatent fill:#f9f9f9
    style Concat fill:#e8e8e8
```

The initialization code at [src/pipelines/pipeline_pose2vid.py:525-535]() creates two parts:

1. **Padding latents**: 12 frames with gradually increasing noise levels
2. **Video latents**: All video frames initialized at maximum noise (timestep 999)

**Sources:** [src/pipelines/pipeline_pose2vid.py:525-535]()

### Motion Interpolation

Motion hidden states are interpolated between the reference face and the first driving frame to create smooth padding:

```python
# At line 585-586
init_motion_hidden_states = self.interpolate_tensors(
    neg_motion_hidden_states,      # Reference face motion
    motion_hidden_states[:,:1],    # First frame motion
    num=padding_num+1              # 13 interpolated frames
)[:,:-1]                           # Take first 12
```

The `interpolate_tensors` method at [src/pipelines/pipeline_pose2vid.py:396-412]() performs linear interpolation:

$$
\text{result}_i = (1 - \alpha_i) \cdot a + \alpha_i \cdot b
$$

where $\alpha_i \in [0, 1]$ for $i \in [0, \text{num}-1]$.

**Sources:** [src/pipelines/pipeline_pose2vid.py:585-586](), [src/pipelines/pipeline_pose2vid.py:396-412]()

---

## Motion Bank and History Keyframe Mechanism

### Motion Tracking System

The motion bank tracks reference motion states and detects when the current motion diverges significantly:

```mermaid
graph TB
    subgraph "Motion Bank Initialization"
        RefFace["Reference Face<br/>ref_face_cond_tensor"]
        MotionEnc["Motion Encoder"]
        InitBank["motion_bank<br/>=neg_motion_hidden_states<br/>(1,1,c)"]
    end
    
    subgraph "Distance Calculation"
        Bank["Motion Bank<br/>(b,f1,c1,c2)"]
        NewMotion["Current Motion<br/>(b,f2,c1,c2)"]
        Flatten["Flatten Tensors"]
        CalcDist["torch.cdist(B,A,p=2)<br/>pairwise L2 distance"]
        MinDist["min_dist across bank<br/>only check first frame"]
    end
    
    subgraph "Update Decision"
        Threshold["threshold=17.0"]
        Compare["min_dist[:1] > threshold"]
        AddFlag["add_flag=True<br/>Add to bank"]
        NoAdd["add_flag=False<br/>Keep bank unchanged"]
    end
    
    RefFace --> MotionEnc
    MotionEnc --> InitBank
    InitBank --> Bank
    NewMotion --> Flatten
    Bank --> Flatten
    Flatten --> CalcDist
    CalcDist --> MinDist
    MinDist --> Compare
    Threshold --> Compare
    Compare -->|"Yes"| AddFlag
    Compare -->|"No"| NoAdd

    style CalcDist fill:#e8e8e8
    style AddFlag fill:#f9f9f9
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:414-437](), [src/pipelines/pipeline_pose2vid.py:589](), [src/pipelines/pipeline_pose2vid.py:608-610]()

### Distance Calculation Implementation

The `calculate_dis` method at [src/pipelines/pipeline_pose2vid.py:414-437]() implements motion divergence detection:

| Step | Operation | Shape |
|------|-----------|-------|
| 1. Flatten | `A.view(f1, -1)` | (f1, c1*c2) |
| 2. Flatten | `B.view(f2, -1)` | (f2, c1*c2) |
| 3. Distance | `torch.cdist(B, A, p=2)` | (f2, f1) |
| 4. Minimum | `dist.min(dim=1)` | (f2,) |
| 5. Check | `min_dist[:1] > threshold` | (1,) |

Only the **first frame** of the current window is checked for divergence (line 427), which represents the starting state of the new motion.

**Sources:** [src/pipelines/pipeline_pose2vid.py:414-437]()

### History Keyframe Update Trigger

The history keyframe update is triggered when:

1. **Position check**: `l > temporal_adaptive_step * temporal_window_size * 2` (after processing at least 2 full adaptive steps = frame 24+)
2. **Bank size check**: `motion_bank.shape[1] < 4` (bank has fewer than 4 keyframes)
3. **Distance check**: Motion distance > 17.0 threshold

When triggered, the system:
1. Clears the reference attention writer
2. Processes the first frame of `pred_original_sample` through `reference_unet`
3. Updates the reference attention reader with new history keyframe via `update_hkf`

**Sources:** [src/pipelines/pipeline_pose2vid.py:608-610](), [src/pipelines/pipeline_pose2vid.py:668-678]()

---

## Temporal Module Architecture

### Neural Network Components

The temporal consistency is maintained through specialized temporal modules configured in [configs/inference/inference_stage3.yaml:25-35]():

```mermaid
graph TB
    subgraph "Temporal Module Configuration"
        Type["temporal_module_type: Vanilla"]
        NumHeads["num_attention_heads: 8"]
        NumBlocks["num_transformer_block: 1"]
        AttType["attention_block_types<br/>- Temporal_Self<br/>- Temporal_Self"]
        PosEnc["temporal_position_encoding: true"]
        MaxLen["temporal_position_encoding_max_len: 32"]
    end
    
    subgraph "Motion Module Configuration"
        MType["motion_module_type: Vanilla"]
        MNumHeads["num_attention_heads: 8"]
        MNumBlocks["num_transformer_block: 1"]
        MAttType["attention_block_types<br/>- Spatial_Cross<br/>- Spatial_Cross"]
        MPosEnc["temporal_position_encoding: false"]
        MCrossDim["cross_attention_dim: 16"]
    end
    
    subgraph "Integration Points"
        Resolutions["motion_module_resolutions<br/>[1,2,4,8]"]
        MidBlock["motion_module_mid_block: true"]
        DecoderOnly["motion_module_decoder_only: false"]
    end
    
    Type --> AttType
    NumHeads --> AttType
    AttType --> PosEnc
    
    MType --> MAttType
    MNumHeads --> MAttType
    MAttType --> MCrossDim
    
    Resolutions --> MidBlock
    MidBlock --> DecoderOnly

    style AttType fill:#e8e8e8
    style MAttType fill:#e8e8e8
```

**Sources:** [configs/inference/inference_stage3.yaml:1-35]()

### Temporal vs Motion Modules

The system uses two distinct module types:

| Module Type | Purpose | Attention Type | Position Encoding |
|-------------|---------|----------------|-------------------|
| **Temporal Module** | Maintain temporal consistency across frames | Temporal_Self | Enabled (max_len=32) |
| **Motion Module** | Inject motion and pose conditioning | Spatial_Cross | Disabled |

The **temporal module** uses self-attention across the temporal dimension to ensure frame coherence. The **motion module** uses cross-attention to integrate motion and pose features spatially within each frame.

**Sources:** [configs/inference/inference_stage3.yaml:14-35]()

---

## Denoising Step Integration

### Per-Window Denoising

Each window undergoes `jump` denoising steps where `jump = num_inference_steps // temporal_adaptive_step = 4 // 4 = 1`:

```mermaid
graph TB
    subgraph "Timestep Schedule"
        FullSchedule["Full Timesteps<br/>[999, 666, 333, 0]"]
        JumpCalc["jump=num_inference_steps/adaptive_step<br/>=4/4=1"]
        PerWindow["Per Window: 1 step<br/>from reversed schedule"]
    end
    
    subgraph "Window Processing"
        W0["Window 0<br/>timesteps=[999,999,999,999,<br/>666,666,666,666,<br/>333,333,333,333,<br/>0,0,0,0]"]
        W1["Window 1<br/>Same pattern<br/>offset by 4 frames"]
    end
    
    subgraph "Scheduler Step"
        Extract["Extract Window Latents<br/>latents[:,:,l:r,:,:]"]
        CFG["Classifier-Free Guidance<br/>if guidance_scale>1.0"]
        UNet["Denoising UNet<br/>+ Temporal Modules"]
        Step["scheduler.step<br/>returns (latents, pred_original)"]
        Blend["Blend Strategy<br/>keep pred_original[:,:,:4]<br/>keep mid_latents[:,:,4:]"]
    end
    
    FullSchedule --> JumpCalc
    JumpCalc --> PerWindow
    PerWindow --> W0
    PerWindow --> W1
    
    Extract --> CFG
    CFG --> UNet
    UNet --> Step
    Step --> Blend

    style Step fill:#e8e8e8
    style Blend fill:#f9f9f9
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:472-474](), [src/pipelines/pipeline_pose2vid.py:629-665]()

### Latent Blending Strategy

After each denoising step, the scheduler returns two outputs:
1. `mid_latents`: The denoised latents for the next timestep
2. `pred_original_sample`: The predicted clean latent (x0 prediction)

The blending strategy at [src/pipelines/pipeline_pose2vid.py:662-665]() prioritizes the predicted clean latents for the first `temporal_window_size` frames:

```python
mid_latents = torch.cat([
    pred_original_sample[:,:,:temporal_window_size],  # Use clean prediction for first 4 frames
    mid_latents[:,:,temporal_window_size:],           # Use noisy prediction for remaining frames
], dim=2)
```

This ensures that the **primary window frames** (the non-overlapping part) receive the highest quality denoising, while the overlap region continues through the denoising schedule.

**Sources:** [src/pipelines/pipeline_pose2vid.py:656-665]()

---

## Streaming Pipeline Architecture

The `Pose2VideoPipeline_Stream` class at [src/pipelines/pipeline_pose2vid.py:701-962]() implements a memory-efficient streaming variant that processes videos incrementally. This pipeline is used in online inference mode and differs significantly from the standard pipeline.

### Streaming Processing Loop

```mermaid
graph TB
    subgraph "Streaming Initialization"
        Init["Initialize State<br/>- noise_latents (12 frames)<br/>- motion_bank<br/>- final_videos=[]"]
        Pad["Pad Input<br/>extend tgt_images/face_images<br/>with reversed last 12 frames"]
    end
    
    subgraph "Per-Window Processing"
        Loop["For i in windows+adaptive_step-1"]
        Extract["Extract Window<br/>tgt_images[l:r]<br/>face_images[l:r]<br/>(4 frames each)"]
        Process["Process Current Window<br/>- Extract pose/motion features<br/>- Compute keypoints online"]
        Accumulate["Accumulate State<br/>motion_pile.append()<br/>pose_pile.append()"]
        Concat["Concatenate State<br/>motion_hidden_states from pile<br/>pose_feas from pile"]
        Denoise["Denoise Window<br/>noise_latents + new latents"]
        Update["Update noise_latents<br/>keep last 12 frames"]
        Decode["Decode First 4 Frames<br/>if i > adaptive_step-2"]
        Append["Append to final_videos"]
    end
    
    Init --> Pad
    Pad --> Loop
    Loop --> Extract
    Extract --> Process
    Process --> Accumulate
    Accumulate --> Concat
    Concat --> Denoise
    Denoise --> Update
    Update --> Decode
    Decode --> Append
    Append --> Loop

    style Denoise fill:#e8e8e8
    style Decode fill:#e8e8e8
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:747-962]()

### State Management in Streaming Mode

Unlike the standard pipeline that initializes all latents upfront, the streaming pipeline maintains rolling state:

| State Variable | Shape | Purpose |
|----------------|-------|---------|
| `noise_latents` | (b,4,12,h,w) | Padding frames from previous window |
| `motion_hidden_states` | Accumulated | Motion features for current + padding |
| `pose_feas` | Accumulated | Pose features for current + padding |
| `final_videos` | List of tensors | Progressively decoded video chunks |

At each iteration (lines 856-949):

1. **Extract current driving frames** (lines 860-861): 4 new frames
2. **Compute pose/motion features** (lines 863-887): Online keypoint extraction and motion encoding
3. **Accumulate state** (lines 889-896): Append to or update motion_pile/pose_pile
4. **Concatenate** (lines 917-920): Build full conditioning from accumulated state
5. **Denoise** (lines 901-932): Denoise concatenated latents (12 padding + 4 new)
6. **Update state** (line 934): Extract last 12 frames as new noise_latents
7. **Decode and output** (lines 946-948): Decode first 4 frames after initial warmup

**Sources:** [src/pipelines/pipeline_pose2vid.py:833-949]()

### Online Keypoint Extraction

The streaming pipeline uses `interpolate_kps_online` for the first iteration and `get_kps` for subsequent iterations:

```mermaid
graph TB
    subgraph "First Iteration (i=0)"
        Init["interpolate_kps_online<br/>(ref_cond, tgt_cond, num_interp=13)"]
        Output1["Returns:<br/>- mot_bbox_param (13 frames)<br/>- kps_ref<br/>- kps_frame1<br/>- kps_dri"]
        Store["Store kps_ref, kps_frame1<br/>for future iterations"]
    end
    
    subgraph "Subsequent Iterations (i>0)"
        Reuse["get_kps<br/>(kps_ref, kps_frame1, tgt_cond)"]
        Output2["Returns:<br/>- mot_bbox_param (4 frames)<br/>- kps_dri"]
    end
    
    Init --> Output1
    Output1 --> Store
    Reuse --> Output2

    style Init fill:#e8e8e8
    style Reuse fill:#e8e8e8
```

This optimization avoids recomputing the reference keypoints on every iteration, significantly reducing computational overhead.

**Sources:** [src/pipelines/pipeline_pose2vid.py:869-871]()

### Streaming Output Accumulation

The streaming pipeline only decodes frames after the initial warmup period:

```python
# At line 946-948
if i > temporal_adaptive_step - 2:  # After warmup (i >= 2)
    video_pile = self.decode_latents(pred_original_sample[:,:,:temporal_window_size])
    final_videos.append(video_pile)
```

This means:
- Iterations 0-1: No output (warmup)
- Iterations 2+: Output 4 frames per iteration

The final concatenation at line 954 produces the complete video.

**Sources:** [src/pipelines/pipeline_pose2vid.py:946-954]()

---

## PersonaLive Wrapper Streaming Implementation

The `PersonaLive` class in [src/wrapper.py:29-406]() implements a similar streaming strategy for online inference, using deques to manage rolling state.

### Wrapper State Management

```mermaid
graph TB
    subgraph "Initialization (reset method)"
        FirstFrame["first_frame=True"]
        MotionBank["motion_bank=None"]
        Count["count=0"]
        NumKHF["num_khf=0"]
        LatentsPile["latents_pile=deque()"]
        PosePile["pose_pile=deque()"]
        MotionPile["motion_pile=deque()"]
        ClearRef["Clear reference attention"]
    end
    
    subgraph "First Frame Processing"
        Interpolate["Interpolate 13 motion states<br/>from ref to first frame"]
        FillPiles["Fill piles with padding:<br/>- latents_pile: 3 windows<br/>- motion_pile: 3 windows + current<br/>- pose_pile: 4 windows"]
        InitBank["motion_bank = ref_motion"]
    end
    
    subgraph "Subsequent Frames"
        AppendNew["Append new window:<br/>- latents_pile<br/>- motion_pile<br/>- pose_pile"]
        Denoise["Denoise all windows<br/>from concatenated piles"]
        UpdatePiles["Update latents_pile<br/>redistributing denoised latents"]
        PopOldest["Pop oldest from piles"]
        DecodeFirst["Decode first window<br/>return 4 frames"]
    end
    
    FirstFrame --> Interpolate
    MotionBank --> InitBank
    Interpolate --> FillPiles
    FillPiles --> AppendNew
    AppendNew --> Denoise
    Denoise --> UpdatePiles
    UpdatePiles --> PopOldest
    PopOldest --> DecodeFirst

    style Denoise fill:#e8e8e8
    style DecodeFirst fill:#e8e8e8
```

**Sources:** [src/wrapper.py:145-154](), [src/wrapper.py:276-406]()

### Deque-Based State Management

The wrapper uses Python deques for efficient append/pop operations:

```python
# At lines 150-152
self.latents_pile = deque([])
self.pose_pile = deque([])
self.motion_pile = deque([])
```

Each deque maintains `temporal_adaptive_step` (4) windows:

| Pile | Contents per Window | Total Size |
|------|---------------------|------------|
| `latents_pile` | (1,4,4,h,w) | 4 windows = 16 frames |
| `motion_pile` | (1,4,c1,c2) | 4 windows = 16 motion states |
| `pose_pile` | (1,c,4,h,w) | 4 windows = 16 pose features |

The key operations:
- **Append** (lines 330-343): Add new window to each pile
- **Concatenate** (lines 346-347): Merge all windows for denoising
- **Redistribute** (lines 393-394): Split denoised latents back into windows
- **Pop** (lines 396-398): Remove oldest window

**Sources:** [src/wrapper.py:150-152](), [src/wrapper.py:330-398]()

### First Frame Initialization

The first frame processing at [src/wrapper.py:286-336]() is special:

1. **Compute interpolated motion states** (lines 287-313): 13 interpolated states from reference to first driving frame
2. **Initialize padding windows** (lines 314-318): Fill first 3 windows with interpolated motion
3. **Initialize latents** (lines 202-210): Create noisy latents for padding windows
4. **Set motion bank** (line 320): Initialize with reference motion

This creates a smooth transition from the static reference image to animated content.

**Sources:** [src/wrapper.py:286-336]()

### History Keyframe Triggering in Wrapper

The wrapper implements motion bank distance checking at [src/wrapper.py:349-351]():

```python
if self.count > 8:  # After 8 iterations (32 frames)
    idx_to_add, self.motion_bank, idx_his = self.calculate_dis(
        self.motion_bank, motion_hidden_state, threshold=17.
    )
```

If motion divergence is detected and `num_khf < 3`, the wrapper updates the reference attention with a new history keyframe (lines 380-390).

**Sources:** [src/wrapper.py:349-351](), [src/wrapper.py:380-390]()

---

## Output Extraction and Post-Processing

### Removing Padding Frames

After the complete denoising loop, the padding frames are removed to extract only the requested video length:

```python
# At line 684
latents = latents[:, :, padding_num:video_length+padding_num, :, :]
```

For a 16-frame video with 12 padding frames:
- Total processed latents: 28 frames (indices 0-27)
- Extracted video: frames 12-27 (16 frames)

```mermaid
graph LR
    subgraph "Latent Tensor Structure"
        Pad["Padding<br/>frames 0-11"]
        Video["Video<br/>frames 12-27"]
        ExtraPad["Extra Padding<br/>frames 28+"]
    end
    
    subgraph "Extraction"
        Start["Start Index<br/>padding_num=12"]
        End["End Index<br/>video_length+padding_num=28"]
        Output["Output Latents<br/>16 frames"]
    end
    
    Pad --> Start
    Video --> Output
    Start --> End
    End --> Output

    style Output fill:#e8e8e8
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:684]()

### VAE Decoding

The extracted latents are decoded using the VAE decoder with chunked processing at [src/pipelines/pipeline_pose2vid.py:128-140]():

```python
def decode_latents(self, latents, decode_chunk_size=16):
    video_length = latents.shape[2]
    latents = 1 / 0.18215 * latents  # Scale factor
    latents = rearrange(latents, "b c f h w -> (b f) c h w")
    
    video = []
    for frame_idx in range(0, latents.shape[0], decode_chunk_size):
        video.append(self.vae.decode(latents[frame_idx : frame_idx + decode_chunk_size]).sample)
    
    video = torch.cat(video)
    video = rearrange(video, "(b f) c h w -> b c f h w", f=video_length)
    video = (video / 2 + 0.5).clamp(0, 1)
    return video.cpu().float().numpy()
```

The chunked approach prevents out-of-memory errors when decoding long videos.

**Sources:** [src/pipelines/pipeline_pose2vid.py:128-140](), [src/pipelines/pipeline_pose2vid.py:686-690]()

---

## Key Design Rationale

The temporal processing system achieves several critical objectives:

| Design Element | Purpose | Benefit |
|----------------|---------|---------|
| **Overlapping windows during processing** | Smooth transitions across window boundaries | Better temporal consistency |
| **Non-overlapping output extraction** | Only first 4 frames per window contribute to output | Efficient, no redundant computation |
| **Padding frames (12)** | Smooth initialization from reference | Prevents discontinuities at video start |
| **Adaptive step = window size** | Output advances by 4 frames per iteration | Balanced speed and quality |
| **Motion bank (max 4 keyframes)** | Track significant motion changes | Adapts reference attention to new poses |
| **Distance threshold (17.0)** | Balance between adaptation and stability | Prevents excessive keyframe updates |
| **Blend strategy** | Prioritize clean predictions for primary frames | Higher quality for output frames |
| **1 denoising step per window** | Extremely fast processing | Real-time performance (4 total steps) |
| **Streaming variant** | Process incrementally with state management | Minimal memory for infinite videos |
| **Deque-based state (wrapper)** | Rolling window state management | Efficient online inference |

**Sources:** [src/pipelines/pipeline_pose2vid.py:455-699]()

---

## Performance Characteristics

The temporal processing configuration directly impacts generation performance:

```mermaid
graph TB
    subgraph "Generation Speed"
        WinSize["window_size=4"]
        Steps["num_inference_steps=4"]
        StepPerWin["steps_per_window<br/>=1"]
        TimePerWin["Time per window<br/>~0.25-0.5s with TensorRT"]
        FPS["Achievable FPS<br/>~8-16 fps real-time"]
    end
    
    subgraph "Memory Usage"
        WindowMem["Active window memory<br/>4*16 latents + attention"]
        BankMem["Motion bank memory<br/>max 4 keyframes"]
        RefMem["Reference attention<br/>cached across windows"]
        TotalMem["Total ~12GB VRAM<br/>with TensorRT optimization"]
    end
    
    WinSize --> StepPerWin
    Steps --> StepPerWin
    StepPerWin --> TimePerWin
    TimePerWin --> FPS
    
    WinSize --> WindowMem
    BankMem --> TotalMem
    RefMem --> TotalMem
    WindowMem --> TotalMem

    style TimePerWin fill:#e8e8e8
    style TotalMem fill:#e8e8e8
```

**Sources:** [configs/prompts/personalive_online.yaml:1-11]()

---

# Page: Motion and Pose Guidance

# Motion and Pose Guidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/wrapper.py
- src/wrapper_trt.py

</details>



## Purpose and Scope

This page explains how PersonaLive uses motion and pose information to guide the generation process. It covers the motion encoder, pose guider, reference attention control mechanism, motion bank system, and adaptive history keyframes that maintain quality across diverse motions.

For information about the temporal windowing and frame consistency, see [Temporal Processing](#3.3). For the complete model architecture, see [Model Components](#3.2).

---

## Overview

PersonaLive employs a multi-modal guidance strategy that combines four distinct conditioning signals to drive animation:

1. **3D Pose Keypoints**: Extracted from driving frames and rendered as visual guidance
2. **Motion Features**: Encoded from cropped facial patches 
3. **Reference Spatial Features**: Extracted from the reference portrait via attention control
4. **Semantic Features**: CLIP embeddings from the reference image

The system dynamically tracks motion diversity through a **Motion Bank** and adaptively adds up to 3 **History Keyframes** when significant new motions are detected, ensuring consistent quality across infinite-length generation.

```mermaid
graph TB
    subgraph "Input Processing"
        RefImg["Reference Image"]
        DrivingFrame["Driving Frame"]
    end
    
    subgraph "Motion Pipeline"
        ME["MotionExtractor<br/>(pose_encoder)"]
        DrawKP["draw_keypoints()"]
        CropFace["crop_face_tensor()"]
        MotEnc["MotEncoder<br/>(motion_encoder)"]
        
        DrivingFrame --> ME
        ME -->|"3D keypoints"| DrawKP
        ME -->|"kps_dri"| CropFace
        DrawKP -->|"keypoints tensor"| PoseGuide
        DrivingFrame --> CropFace
        CropFace -->|"face patches"| MotEnc
        MotEnc -->|"motion features"| MotionBank
    end
    
    subgraph "Pose Pipeline"
        PoseGuide["PoseGuider<br/>(pose_guider)"]
        PoseGuide -->|"pose_cond_fea"| DenUNet
    end
    
    subgraph "Reference Pipeline"
        RefUNet["reference_unet"]
        Writer["ReferenceAttentionControl<br/>(mode=write)"]
        Reader["ReferenceAttentionControl<br/>(mode=read)"]
        
        RefImg --> RefUNet
        RefUNet --> Writer
        Writer -->|"spatial features"| Reader
        Reader --> DenUNet
    end
    
    subgraph "Adaptive System"
        MotionBank["Motion Bank"]
        CalcDis["calculate_dis()"]
        HKF["History Keyframes<br/>(max 3)"]
        
        MotionBank --> CalcDis
        MotEnc --> CalcDis
        CalcDis -->|"threshold > 17"| HKF
        HKF -->|"update features"| Reader
    end
    
    subgraph "Generation"
        DenUNet["denoising_unet<br/>(UNet3DConditionModel)"]
        DenUNet -->|"latents"| Output["Generated Frames"]
    end
    
    MotEnc -->|"motion_hidden_states"| DenUNet
```

**Sources:** [src/wrapper.py:1-406](), [src/wrapper_trt.py:1-348]()

---

## Motion Extraction and Encoding

### 3D Keypoint Extraction

The `MotionExtractor` (initialized as `pose_encoder`) extracts 21 3D facial keypoints from each driving frame. For the first frame, it performs interpolation between the reference and driving frame to create smooth transitions.

```mermaid
graph LR
    subgraph "First Frame Processing"
        RefCond["ref_cond_tensor<br/>(256x256)"]
        TgtCond["tgt_cond_tensor<br/>(256x256)"]
        InterpKps["interpolate_kps_online()"]
        
        RefCond --> InterpKps
        TgtCond --> InterpKps
        InterpKps -->|"13 interpolated frames"| KpsOut["mot_bbox_param<br/>kps_ref<br/>kps_frame1<br/>kps_dri"]
    end
    
    subgraph "Subsequent Frames"
        Saved["kps_ref<br/>kps_frame1"]
        GetKps["get_kps()"]
        
        Saved --> GetKps
        TgtCond --> GetKps
        GetKps -->|"mot_bbox_param<br/>kps_dri"| KpsOut2["motion keypoints"]
    end
```

**Key Operations:**

- **Initialization** [src/wrapper.py:65-68](): `MotionExtractor(num_kp=21)` loads the motion extraction model
- **First Frame** [src/wrapper.py:286-289](): `interpolate_kps_online(ref, tgt, num_interp=12+1)` creates 13 interpolated keypoint sets
- **Subsequent Frames** [src/wrapper.py:290-291](): `get_kps(kps_ref, kps_frame1, tgt)` extracts keypoints using cached reference state

**Sources:** [src/wrapper.py:65-68](), [src/wrapper.py:286-291](), [src/liveportrait/motion_extractor.py]()

### Visual Keypoint Rendering

Extracted 3D keypoints are rendered into visual tensors using `draw_keypoints()`, which creates a spatial representation of facial landmarks suitable for neural network conditioning.

| Function | Input | Output | Purpose |
|----------|-------|--------|---------|
| `draw_keypoints()` | `mot_bbox_param` (keypoint parameters) | Visual tensor `(F, C, 1, H, W)` | Renders keypoints as visual guidance |
| `get_boxes()` | `kps_dri` (keypoint coordinates) | Bounding boxes `[(left, top, right, bot), ...]` | Computes face crop regions |

**Implementation:** [src/wrapper.py:293-296]()

```python
keypoints = draw_keypoints(mot_bbox_param, device=device)
boxes = get_boxes(kps_dri)
keypoints = rearrange(keypoints.unsqueeze(2), 'f c b h w -> b c f h w')
```

**Sources:** [src/wrapper.py:293-296](), [src/utils/util.py]()

### Facial Motion Encoding

The `MotEncoder` processes cropped facial patches to extract motion features. This module is critical for capturing subtle facial expressions and movements.

```mermaid
graph TB
    subgraph "Face Cropping"
        RefTensor["ref_image_tensor"]
        DrivingFrames["driving frames"]
        Boxes["face bounding boxes"]
        
        RefTensor -->|"first frame only"| CropRef["crop_face_tensor()"]
        DrivingFrames --> CropDriving["crop_face_tensor()"]
        Boxes --> CropRef
        Boxes --> CropDriving
        
        CropRef -->|"224x224"| RefFace["reference face"]
        CropDriving -->|"224x224"| DrivingFaces["driving faces"]
    end
    
    subgraph "Motion Encoding"
        Concat["concatenate patches"]
        MotEncoder["MotEncoder<br/>(motion_encoder)"]
        
        RefFace --> Concat
        DrivingFaces --> Concat
        Concat -->|"(B, C, F+1, H, W)"| MotEncoder
        MotEncoder -->|"motion_hidden_states"| Features["(B, F+1, 1, D)"]
    end
    
    subgraph "First Frame Processing"
        Split["split ref/driving"]
        Interp["interpolate_tensors()"]
        
        Features --> Split
        Split -->|"ref_motion"| Interp
        Split -->|"dri_motion[:,:1]"| Interp
        Interp -->|"13 frames"| InitMotion["init_motion_hidden_states"]
    end
```

**Key Operations:**

- **Face Cropping** [src/wrapper.py:221-232](): `crop_face_tensor()` extracts and resizes face regions to 224×224
- **First Frame** [src/wrapper.py:299-318](): Encodes reference + driving face, interpolates between them
- **Subsequent Frames** [src/wrapper.py:322-328](): Encodes only driving faces
- **Feature Storage** [src/wrapper.py:317-318](), [src/wrapper.py:328](): Appends to `motion_pile` deque

**Sources:** [src/wrapper.py:221-232](), [src/wrapper.py:299-328](), [src/models/motion_encoder/encoder.py]()

---

## Pose Guidance System

The `PoseGuider` transforms visual keypoint representations into conditioning features that guide the denoising UNet. It acts as a learned mapping from sparse geometric information to dense spatial guidance.

### PoseGuider Architecture

The PoseGuider is initialized at [src/wrapper.py:55-58]() and processes keypoint tensors to produce `pose_cond_fea`:

```mermaid
graph LR
    subgraph "Input"
        Keypoints["keypoints<br/>(B, C, F, H, W)<br/>visual rendering"]
    end
    
    subgraph "PoseGuider Model"
        PG["PoseGuider<br/>Conv layers"]
    end
    
    subgraph "Output"
        PoseFea["pose_cond_fea<br/>(B, C, F, H/8, W/8)<br/>latent resolution"]
    end
    
    Keypoints --> PG
    PG --> PoseFea
    PoseFea --> DenUNet["denoising_unet<br/>conditioning input"]
```

**Processing Details:**

| Stage | Input Shape | Output Shape | Purpose |
|-------|-------------|--------------|---------|
| Keypoint Rendering | `(F, C, 1, H, W)` | `(B, C, F, H, W)` | Rearrange for batch processing |
| First Frame | `(B, C, 12, H, W)` | `pose_cond_fea` | Process interpolated poses |
| Subsequent Frames | `(B, C, 1, H, W)` | `pose_cond_fea` | Process single frame pose |
| Storage | - | `pose_pile` deque | Temporal buffering |

**Implementation:** [src/wrapper.py:330-338]()

```python
pose_fea = self.pose_guider(keypoints)
if self.first_frame:
    for i in range(temporal_adaptive_step):
        l = i * temporal_window_size
        r = (i+1) * temporal_window_size
        self.pose_pile.append(pose_fea[:,:,l:r])
    self.first_frame = False
else:
    self.pose_pile.append(pose_fea)
```

**Sources:** [src/wrapper.py:55-58](), [src/wrapper.py:330-338](), [src/models/pose_guider.py]()

### Integration with Denoising UNet

The concatenated pose features from `pose_pile` are passed directly to the denoising UNet as spatial conditioning:

[src/wrapper.py:347](): `pose_cond_fea=torch.cat(list(self.pose_pile), dim=2)`

[src/wrapper.py:363](): Passed to `denoising_unet(..., pose_cond_fea=pose_cond_fea, ...)`

**Sources:** [src/wrapper.py:347](), [src/wrapper.py:358-365]()

---

## Reference Attention Control

The `ReferenceAttentionControl` mechanism enables the denoising UNet to access spatial features from the reference portrait, ensuring generated frames maintain the identity and style of the reference.

### Writer-Reader Architecture

```mermaid
graph TB
    subgraph "Reference Processing (Once)"
        RefImg["reference image"]
        RefLatent["ref_image_latents<br/>(B, 4, H/8, W/8)"]
        RefUNet["reference_unet<br/>UNet2DConditionModel"]
        Writer["ReferenceAttentionControl<br/>mode='write'<br/>batch_size=1<br/>fusion_blocks='full'"]
        
        RefImg --> VAE["VAE encode"]
        VAE --> RefLatent
        RefLatent --> RefUNet
        RefUNet -->|"intermediate features"| Writer
        Writer -->|"store features"| Cache["reference_hidden_states<br/>16 feature maps"]
    end
    
    subgraph "Generation (Every Frame)"
        Reader["ReferenceAttentionControl<br/>mode='read'<br/>batch_size=1<br/>fusion_blocks='full'<br/>cache_kv=True"]
        DenUNet["denoising_unet<br/>UNet3DConditionModel"]
        
        Cache -->|"update()"| Reader
        Reader -->|"inject features"| DenUNet
        DenUNet --> Output["generated frames"]
    end
    
    subgraph "History Keyframes"
        HKF["History Keyframe Trigger"]
        NewLatent["pred_original_sample[:,:,0]"]
        UpdateHKF["update_hkf()"]
        
        NewLatent --> RefUNet
        RefUNet --> Writer
        Writer --> UpdateHKF
        UpdateHKF -->|"append features"| Reader
        HKF -.->|"when distance > 17"| NewLatent
    end
```

**Initialization:** [src/wrapper.py:96-110]()

```python
self.reference_control_writer = ReferenceAttentionControl(
    self.reference_unet,
    do_classifier_free_guidance=False,
    mode="write",
    batch_size=cfg.batch_size,
    fusion_blocks="full",
)
self.reference_control_reader = ReferenceAttentionControl(
    self.denoising_unet,
    do_classifier_free_guidance=False,
    mode="read",
    batch_size=cfg.batch_size,
    fusion_blocks="full",
    cache_kv=True,
)
```

**Sources:** [src/wrapper.py:96-110](), [src/models/mutual_self_attention.py]()

### Feature Storage and Transfer

The writer stores 16 feature maps from different layers of the reference UNet:

[src/wrapper_trt.py:121-123]():
```python
self.reference_hidden_states_names = ["d00", "d01", "d10", "d11", 
                                      "d20", "d21", "m", "u10", "u11", "u12", 
                                      "u20", "u21", "u22", "u30", "u31", "u32"]
```

**Reference Fusion Process:**

1. **Encode Reference** [src/wrapper.py:185-186](): VAE encodes reference image to latents
2. **Extract Features** [src/wrapper.py:187-192](): Reference UNet forward pass writes features
3. **Transfer Features** [src/wrapper.py:193](): `reference_control_reader.update(reference_control_writer)`
4. **Cache for Generation**: Features remain accessible throughout generation

**Sources:** [src/wrapper.py:185-193](), [src/wrapper_trt.py:121-123]()

### TensorRT Optimization

In the TensorRT wrapper, reference features are prefilled into the engine for optimal performance:

[src/wrapper_trt.py:163](), [src/wrapper_trt.py:180]():
```python
self.unet_work.prefill(encoder_hidden_states = encoder_hidden_states)
self.unet_work.prefill(**{name: self.reference_hidden_states[name] for name in self.reference_hidden_states_names})
```

**Sources:** [src/wrapper_trt.py:163](), [src/wrapper_trt.py:180]()

---

## Motion Bank and History Keyframes

The Motion Bank system tracks motion diversity and triggers adaptive history keyframe updates to maintain quality across diverse facial expressions and head poses.

### Motion Bank Architecture

```mermaid
graph TB
    subgraph "Initialization"
        FirstMotion["first motion encoding"]
        RefMotion["ref_motion<br/>(B, 1, 1, D)"]
        
        FirstMotion --> RefMotion
        RefMotion -->|"initialize"| MotionBank["motion_bank<br/>(B, N, 1, D)"]
    end
    
    subgraph "Distance Calculation"
        NewMotion["motion_hidden_states<br/>(B, F, 1, D)"]
        CalcDis["calculate_dis()<br/>L2 distance"]
        Threshold["threshold = 17.0"]
        
        MotionBank --> CalcDis
        NewMotion --> CalcDis
        CalcDis --> Threshold
        Threshold -->|"min_dist > threshold"| AddMotion["idx_to_add"]
        Threshold -->|"min_dist <= threshold"| NoAdd["no update"]
    end
    
    subgraph "Bank Update"
        AddMotion --> Append["append to motion_bank"]
        Append --> MotionBank
        NewMotion --> Append
    end
    
    subgraph "History Keyframe Trigger"
        AddMotion -->|"len > 0 AND num_khf < 3"| TriggerHKF["trigger HKF update"]
        TriggerHKF --> ExtractLatent["extract first frame latent"]
        ExtractLatent --> RunRefUNet["run reference_unet"]
        RunRefUNet --> UpdateFeatures["update_hkf()"]
        UpdateFeatures --> Reader["reference_control_reader"]
    end
    
    Count["self.count > 8"]
    Count -.->|"only after warmup"| CalcDis
```

**Sources:** [src/wrapper.py:253-274](), [src/wrapper.py:320](), [src/wrapper.py:294](), [src/wrapper.py:350-351]()

### Distance Calculation Algorithm

The `calculate_dis()` method compares new motion features against the motion bank using L2 distance:

[src/wrapper.py:253-274]():

| Step | Operation | Purpose |
|------|-----------|---------|
| 1 | Flatten tensors `(B, F, C1, C2)` → `(F, C1×C2)` | Enable pairwise distance computation |
| 2 | `torch.cdist(..., p=2)` | Compute L2 distances between all pairs |
| 3 | `dist.min(dim=1)` | Find minimum distance for each new motion |
| 4 | `min_dist[:1] > threshold` | Check if first new motion is novel |
| 5 | Concatenate if novel | Add to motion bank |

**Key Parameters:**

- **Threshold**: `17.0` [src/wrapper.py:351](), [src/wrapper_trt.py:327]()
- **Warmup Period**: Only activate after `count > 8` [src/wrapper.py:350](), [src/wrapper_trt.py:326]()
- **Max History Keyframes**: `3` [src/wrapper.py:380](), [src/wrapper_trt.py:329]()

**Sources:** [src/wrapper.py:253-274](), [src/wrapper.py:350-351](), [src/wrapper_trt.py:326-329]()

### History Keyframe Updates

When a novel motion is detected, the system generates a history keyframe by encoding the current latent through the reference UNet:

**Standard PyTorch Implementation** [src/wrapper.py:380-390]():

```python
if len(idx_to_add) > 0 and self.num_khf < 3:
    self.reference_control_writer.clear()
    self.reference_unet(
        pred_original_sample[:,:,0].to(self.reference_unet.dtype),
        torch.zeros((batch_size,),dtype=self.dtype,device=self.reference_unet.device),
        encoder_hidden_states=self.encoder_hidden_states,
        return_dict=False,
    )
    self.reference_control_reader.update_hkf(self.reference_control_writer)
    print('add_keyframes')
    self.num_khf += 1
```

**TensorRT Implementation** [src/wrapper_trt.py:329-345]():

```python
if len(idx_to_add) > 0 and self.num_khf < 3:
    latents_first = results['latent_first']
    self.reference_control_writer.clear()
    self.reference_unet(
        latents_first.to(self.reference_unet.dtype),
        torch.zeros((batch_size,),dtype=self.dtype,device=self.reference_unet.device),
        encoder_hidden_states=self.encoder_hidden_states,
        return_dict=False,
    )
    reference_hidden_states = self.reference_control_writer.output()
    for name in self.reference_hidden_states_names:
        self.reference_hidden_states[name] = torch.cat([self.reference_hidden_states[name], reference_hidden_states[name]], dim=1)
    
    torch.cuda.synchronize()
    self.unet_work.prefill(**{name: self.reference_hidden_states[name] for name in self.reference_hidden_states_names})
    print('add_keyframes')
    self.num_khf += 1
```

**Key Differences:**

| Aspect | Standard [wrapper.py] | TensorRT [wrapper_trt.py] |
|--------|----------------------|---------------------------|
| Feature Update | `update_hkf()` method | Manual concatenation |
| Storage | Reader internal cache | Explicit prefill to engine |
| Latent Source | `pred_original_sample[:,:,0]` | `results['latent_first']` |

**Sources:** [src/wrapper.py:380-390](), [src/wrapper_trt.py:329-345]()

---

## Integration in Generation Process

### Complete Guidance Flow

The motion, pose, and reference features are integrated into the denoising UNet at [src/wrapper.py:358-365]():

```python
noise_pred = self.denoising_unet(
    latents_model_input,
    timesteps,
    encoder_hidden_states=[self.encoder_hidden_states,  # CLIP features
                           motion_hidden_state],        # Motion features
    pose_cond_fea=pose_cond_fea,                       # Pose guidance
    return_dict=False,
)[0]
# Reference features injected via reference_control_reader
```

```mermaid
graph TB
    subgraph "Conditioning Inputs"
        CLIP["encoder_hidden_states<br/>CLIP embeddings<br/>(B, 1, D)"]
        Motion["motion_hidden_states<br/>Facial motion<br/>(B, F, 1, D)"]
        Pose["pose_cond_fea<br/>Keypoint guidance<br/>(B, C, F, H/8, W/8)"]
        Ref["reference features<br/>Spatial attention<br/>16 feature maps"]
    end
    
    subgraph "Denoising UNet 3D"
        Input["latents_model_input<br/>(B, 4, F, H/8, W/8)"]
        CondConcat["condition concatenation"]
        SpatialAttn["spatial attention layers"]
        TemporalAttn["temporal attention layers"]
        CrossAttn["cross-attention layers"]
        Output["noise_pred<br/>(B, 4, F, H/8, W/8)"]
        
        Input --> SpatialAttn
        CLIP --> CrossAttn
        Motion --> CrossAttn
        Pose --> CondConcat
        Ref --> SpatialAttn
        
        CondConcat --> SpatialAttn
        SpatialAttn --> TemporalAttn
        TemporalAttn --> CrossAttn
        CrossAttn --> Output
    end
```

**Sources:** [src/wrapper.py:358-365]()

### Temporal Buffer Management

The system maintains three deques for temporal consistency:

| Deque | Content | Size | Update Pattern |
|-------|---------|------|----------------|
| `latents_pile` | Noisy latents | `temporal_adaptive_step` windows | Append new, pop oldest |
| `pose_pile` | Pose guidance features | `temporal_adaptive_step` windows | Append new, pop oldest |
| `motion_pile` | Motion hidden states | `temporal_adaptive_step` windows | Append new, pop oldest |

**Initialization** [src/wrapper.py:150-154]():
```python
self.latents_pile = deque([])
self.pose_pile = deque([])
self.motion_pile = deque([])
```

**Update Pattern** [src/wrapper.py:393-398]():
```python
for i in range(len(self.latents_pile)):
    self.latents_pile[i] = latents_model_input[:, :, i * temporal_adaptive_step : (i + 1) * temporal_adaptive_step, :, :]

self.pose_pile.popleft()
self.motion_pile.popleft()
latents = self.latents_pile.popleft()
```

**Sources:** [src/wrapper.py:150-154](), [src/wrapper.py:393-398]()

### Reset Mechanism

The `reset()` method clears all guidance state for new sessions:

[src/wrapper.py:145-154]():
```python
def reset(self):
    self.first_frame = True
    self.motion_bank = None
    self.count = 0
    self.num_khf = 0
    self.latents_pile = deque([])
    self.pose_pile = deque([])
    self.motion_pile = deque([])
    self.reference_control_writer.clear()
    self.reference_control_reader.clear()
```

**Sources:** [src/wrapper.py:145-154](), [src/wrapper_trt.py:131-136]()

---

## Summary

The Motion and Pose Guidance system provides four complementary conditioning signals:

1. **Motion Features**: Encoded from cropped facial patches, tracked in Motion Bank
2. **Pose Features**: Visual keypoint guidance processed by PoseGuider
3. **Reference Features**: Spatial attention from reference portrait via ReferenceAttentionControl
4. **Semantic Features**: CLIP embeddings from reference image

The adaptive Motion Bank system monitors motion diversity and triggers up to 3 History Keyframes when novel motions exceed a distance threshold of 17.0, ensuring consistent quality across infinite-length generation with diverse facial expressions and head movements.

**Sources:** [src/wrapper.py:1-406](), [src/wrapper_trt.py:1-348](), [src/models/pose_guider.py](), [src/models/motion_encoder/encoder.py](), [src/models/mutual_self_attention.py](), [src/liveportrait/motion_extractor.py]()

---

# Page: Inference Modes

# Inference Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This document provides an overview of PersonaLive's two operational modes: **offline** batch video generation and **online** real-time streaming. It explains the architectural differences, entry points, and how configuration parameters control pipeline behavior. For detailed usage instructions, see [Offline Inference](#4.1) and [Online Inference](#4.2). For performance optimization strategies including xformers and TensorRT, see [Acceleration and Optimization](#4.3).

---

## Mode Overview

PersonaLive supports two distinct inference modes designed for different use cases:

| Mode | Purpose | Input Source | Output Format | Latency Requirements |
|------|---------|--------------|---------------|---------------------|
| **Offline** | Batch video generation | Pre-recorded video files | Fixed-length video file (MP4) | None (post-processing) |
| **Online** | Real-time animation | Live webcam stream | Continuous WebSocket stream | Low (<100ms target) |

Both modes use the same core PersonaLive models but differ in their pipeline implementations, memory management strategies, and I/O handling. Offline mode processes complete videos in a single run, while online mode maintains persistent model state and processes frames incrementally as they arrive from a webcam.

**Sources:** [README.md:96-153]()

---

## Entry Points and Code Organization

### Offline Mode Entry Point

The offline mode is invoked through `inference_offline.py`, which loads configuration from `configs/personalive_offline.yaml` and instantiates one of two pipeline classes based on the `stream_gen` parameter:

```mermaid
graph TB
    User["User Invocation"]
    Script["inference_offline.py"]
    Config["configs/personalive_offline.yaml"]
    
    subgraph "Pipeline Selection"
        StreamParam["stream_gen parameter"]
        StandardPipe["Pose2VideoPipeline<br/>(src/pipelines/pipeline_pose2vid.py)"]
        StreamPipe["Pose2VideoPipeline_Stream<br/>(src/pipelines/pipeline_pose2vid_stream.py)"]
    end
    
    subgraph "Wrapper Layer"
        Wrapper["PersonaLive<br/>(src/wrapper.py)"]
    end
    
    subgraph "Output"
        VideoFile["output/results/video.mp4"]
    end
    
    User --> Script
    Script --> Config
    Config --> StreamParam
    
    StreamParam -->|"stream_gen=False"| StandardPipe
    StreamParam -->|"stream_gen=True"| StreamPipe
    
    StandardPipe --> Wrapper
    StreamPipe --> Wrapper
    
    Wrapper --> VideoFile
```

**Diagram: Offline Mode Architecture and Code Entities**

The `Pose2VideoPipeline` class loads the entire driving video into memory and processes all frames in sequence. The `Pose2VideoPipeline_Stream` variant uses a sliding window approach to reduce peak memory consumption, enabling generation of longer videos on GPUs with limited VRAM (e.g., 12GB).

**Sources:** [README.md:96-113](), [inference_offline.py]()

---

### Online Mode Entry Point

The online mode is invoked through `inference_online.py`, which starts a FastAPI server and selects a wrapper implementation based on the `--acceleration` command-line argument:

```mermaid
graph TB
    User["User Invocation"]
    Script["inference_online.py"]
    AccelArg["--acceleration argument"]
    
    subgraph "Server Layer"
        FastAPI["FastAPI Server<br/>(inference_online.py)"]
        WSEndpoint["/api/ws/{user_id}<br/>WebSocket Endpoint"]
    end
    
    subgraph "Pipeline Layer"
        ConfigOnline["configs/personalive_online.yaml"]
        
        subgraph "Acceleration Paths"
            PathNone["vid2vid.py<br/>Pipeline class"]
            PathXF["vid2vid.py<br/>Pipeline class"]
            PathTRT["vid2vid_trt.py<br/>Pipeline class"]
        end
    end
    
    subgraph "Wrapper Selection"
        WrapperStd["PersonaLive<br/>(src/wrapper.py)"]
        WrapperTRT["PersonaLive_TRT<br/>(src/wrapper_trt.py)"]
    end
    
    subgraph "Process Management"
        GenProc["generate_process<br/>(daemon process)"]
    end
    
    User --> Script
    Script --> AccelArg
    Script --> FastAPI
    
    FastAPI --> ConfigOnline
    FastAPI --> WSEndpoint
    
    AccelArg -->|"none"| PathNone
    AccelArg -->|"xformers"| PathXF
    AccelArg -->|"tensorrt"| PathTRT
    
    PathNone --> WrapperStd
    PathXF --> WrapperStd
    PathTRT --> WrapperTRT
    
    WrapperStd --> GenProc
    WrapperTRT --> GenProc
    
    GenProc --> WSEndpoint
```

**Diagram: Online Mode Architecture and Acceleration Selection**

The `Pipeline` class in `vid2vid.py` or `vid2vid_trt.py` manages multiprocessing, maintaining separate input/output queues for each connected user. The `generate_process` function runs as a daemon process, pulling frames from the input queue, processing them through the PersonaLive wrapper, and pushing results to the output queue. The FastAPI server mediates WebSocket communication between the browser and these queues.

**Sources:** [README.md:115-153](), [inference_online.py]()

---

## Configuration System

Both inference modes are controlled by YAML configuration files that specify model paths, inference parameters, and pipeline behavior:

| Configuration File | Mode | Key Parameters |
|-------------------|------|----------------|
| `configs/personalive_offline.yaml` | Offline | `stream_gen`, `num_frames`, `use_xformers`, `reference_image_path`, `driving_video_path` |
| `configs/personalive_online.yaml` | Online | `acceleration`, `num_frames`, `motion_bank_threshold`, `port` |

### Critical Configuration Parameters

**Offline Mode Parameters:**

- `stream_gen` (boolean): Enables `Pose2VideoPipeline_Stream` for memory-efficient processing. Default: `True`
- `num_frames` (integer): Number of frames to generate per window. Default: 16
- `use_xformers` (boolean): Enables xformers memory-efficient attention. Default: `True`

**Online Mode Parameters:**

- `acceleration` (string): Selection of wrapper implementation. Options: `"none"`, `"xformers"`, `"tensorrt"`
- `motion_bank_threshold` (float): Distance threshold for triggering history keyframe updates. Default: 0.5
- `port` (integer): FastAPI server port. Default: 7860

Command-line arguments can override configuration file values. For example, `python inference_offline.py -L 200 --stream_gen False` overrides the frame limit and disables streaming.

**Sources:** [README.md:100-113](), [README.md:150-152]()

---

## Pipeline Implementation Differences

### Offline Pipeline Characteristics

The offline pipeline implementations (`Pose2VideoPipeline` and `Pose2VideoPipeline_Stream`) follow a synchronous processing model:

1. Load complete driving video from disk
2. Extract pose keypoints for all frames upfront
3. Process frames sequentially or in sliding windows
4. Accumulate all output frames
5. Write final video file to disk

The standard `Pose2VideoPipeline` loads all frames into memory simultaneously, requiring peak VRAM proportional to video length. The `Pose2VideoPipeline_Stream` variant processes frames in overlapping windows, maintaining only the current window in VRAM at any time. This enables generation of videos exceeding 1000 frames on 12GB GPUs.

### Online Pipeline Characteristics

The online pipeline implementations (`Pipeline` in `vid2vid.py` or `vid2vid_trt.py`) follow an asynchronous streaming model:

1. Initialize persistent model state on GPU
2. Wait for frames to arrive via input queue
3. Process each frame immediately upon arrival
4. Push results to output queue without accumulation
5. Maintain state indefinitely for continuous streaming

The multiprocessing architecture isolates the compute-heavy generation loop from the FastAPI server, preventing blocking. Each user session gets dedicated input/output queues, enabling concurrent multi-user support with shared GPU resources. The daemon process automatically terminates when the parent server exits.

**Sources:** [inference_offline.py](), [inference_online.py](), [webcam/vid2vid.py](), [webcam/vid2vid_trt.py]()

---

## Choosing an Inference Mode

The following decision matrix guides mode selection based on use case requirements:

```mermaid
graph TD
    Start["Use Case Requirements"]
    
    Q1{"Real-time<br/>interaction<br/>needed?"}
    Q2{"Input<br/>source?"}
    Q3{"VRAM<br/>constraint?"}
    
    ModeOnline["Online Mode<br/>inference_online.py"]
    ModeOfflineStd["Offline Standard<br/>stream_gen=False"]
    ModeOfflineStream["Offline Streaming<br/>stream_gen=True"]
    
    UseWebcam["Use webcam feed"]
    UseVideoFile["Use pre-recorded video"]
    
    Start --> Q1
    
    Q1 -->|"Yes"| UseWebcam
    Q1 -->|"No"| Q2
    
    UseWebcam --> ModeOnline
    
    Q2 -->|"Webcam"| ModeOnline
    Q2 -->|"Video file"| Q3
    
    Q3 -->|"< 12GB"| ModeOfflineStream
    Q3 -->|"> 12GB"| ModeOfflineStd
```

**Diagram: Mode Selection Decision Tree**

### Mode Comparison Table

| Aspect | Offline Standard | Offline Streaming | Online |
|--------|-----------------|-------------------|--------|
| **Script** | `inference_offline.py` | `inference_offline.py --stream_gen True` | `inference_online.py` |
| **Memory Usage** | High (all frames) | Low (windowed) | Low (single frame) |
| **Processing Speed** | Full GPU batch | Slightly slower | Frame-by-frame |
| **Max Video Length** | Limited by VRAM | Unlimited | Unlimited |
| **Latency** | N/A | N/A | ~50-100ms target |
| **Output** | Single video file | Single video file | WebSocket stream |
| **Use Case** | High-quality batch | Long video on limited VRAM | Live streaming, webcam |

**Sources:** [README.md:96-153]()

---

## Memory and Performance Considerations

### VRAM Requirements

All modes require approximately 12GB VRAM for the base models. Memory consumption varies based on configuration:

- **Offline Standard**: Peak VRAM = `base_models + (num_frames * frame_memory)`
- **Offline Streaming**: Peak VRAM = `base_models + (window_size * frame_memory)` (constant)
- **Online**: Peak VRAM = `base_models + single_frame_memory` (constant)

### Acceleration Impact

The `--acceleration` parameter (online mode) and `--use_xformers` flag (offline mode) affect memory and speed:

| Acceleration | Memory Reduction | Speed Improvement | Compatibility |
|--------------|------------------|-------------------|---------------|
| `none` | Baseline | Baseline | All GPUs (RTX 50-series) |
| `xformers` | ~20% | ~10% | Most GPUs (not RTX 50-series) |
| `tensorrt` | ~5% | ~2x | All GPUs (requires local build) |

TensorRT provides the largest speed improvement but requires running `torch2trt.py` to build device-specific engine files (~20 minutes). xformers offers moderate memory savings with minimal setup but is incompatible with Blackwell architecture (RTX 50-series).

**Sources:** [README.md:109-113](), [README.md:125-148]()

---

## Command-Line Interface Summary

### Offline Mode CLI

```bash
# Basic usage
python inference_offline.py

# With parameters
python inference_offline.py \
    -L 200 \
    --stream_gen True \
    --use_xformers True \
    --reference_image path/to/image.png \
    --driving_video path/to/video.mp4
```

**Key Parameters:**
- `-L`: Maximum number of frames to generate (overrides config)
- `--stream_gen`: Enable streaming pipeline for memory efficiency
- `--use_xformers`: Enable xformers attention (disable for RTX 50-series)
- `--reference_image`: Path to reference portrait
- `--driving_video`: Path to driving video

### Online Mode CLI

```bash
# Basic usage (select one acceleration mode)
python inference_online.py --acceleration none
python inference_online.py --acceleration xformers
python inference_online.py --acceleration tensorrt

# Server will start at http://0.0.0.0:7860
```

**Key Parameters:**
- `--acceleration`: Wrapper selection (`none`, `xformers`, or `tensorrt`)

The online mode does not accept video/image paths via CLI; these are provided through the WebUI upload interface after the server starts.

**Sources:** [README.md:96-113](), [README.md:149-153]()

---

# Page: Offline Inference

# Offline Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py

</details>



## Purpose and Scope

This page documents the offline inference mode of PersonaLive, which enables **batch processing** of portrait animation generation. Offline inference pre-renders complete videos from reference images and driving videos, saving results to disk for later use. This mode prioritizes quality and completeness over real-time performance.

For real-time streaming with live webcam input, see [Online Inference](#4.2). For TensorRT optimization used in online mode, see [TensorRT Optimization](#4.3).

---

## Overview

Offline inference is PersonaLive's batch processing mode, designed for:

- **Pre-rendering video sequences** from reference portraits and driving videos
- **Quality-focused generation** without latency constraints
- **Flexible video length** processing (configurable via command-line)
- **Standard PyTorch execution** without TensorRT optimization requirements

The offline mode can run on CPU or GPU, does not require NVIDIA-specific acceleration, and processes all frames before producing output videos.

**Sources:** [README.md:81-84](), [inference_offline.py:1-255]()

---

## Entry Point and Command-Line Interface

### Script Execution

The offline inference entry point is `inference_offline.py`, invoked as:

```bash
python inference_offline.py
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--config` | str | `configs/prompts/personalive_offline.yaml` | Path to configuration file |
| `--name` | str | `personalive_offline` | Experiment name for output directory |
| `-W` | int | 512 | Output video width |
| `-H` | int | 512 | Output video height |
| `-L` | int | 100 | Maximum video length (frames) |
| `--seed` | int | 42 | Random seed for reproducibility |
| `--device` | str | `cuda` | Compute device (`cuda` or `cpu`) |

The script parses arguments via `parse_args()` function and passes them to the main processing loop.

**Sources:** [inference_offline.py:29-40]()

---

## Configuration System

### Configuration Loading

Offline inference uses a hierarchical configuration structure:

```mermaid
graph TB
    CLI["Command-Line Arguments<br/>--config flag"]
    OfflineConfig["personalive_offline.yaml<br/>Main Configuration"]
    InferenceConfig["inference_stage3.yaml<br/>UNet + Scheduler Config"]
    TestCases["test_cases section<br/>Reference/Driving pairs"]
    
    CLI --> OfflineConfig
    OfflineConfig --> InferenceConfig
    OfflineConfig --> TestCases
    
    OfflineConfig --> |"vae_path"| VAEPath["VAE model path"]
    OfflineConfig --> |"pretrained_base_model_path"| SDPath["Stable Diffusion base"]
    OfflineConfig --> |"denoising_unet_path"| WeightPaths["PersonaLive weights"]
    OfflineConfig --> |"image_encoder_path"| CLIPPath["CLIP encoder"]
    
    InferenceConfig --> |"unet_additional_kwargs"| UNetConfig["UNet architecture"]
    InferenceConfig --> |"noise_scheduler_kwargs"| SchedulerConfig["DDIM scheduler params"]
```

The configuration is loaded using OmegaConf at [inference_offline.py:45](), enabling YAML-based structured configuration with attribute-style access.

### Test Cases Structure

The configuration file contains a `test_cases` section mapping reference images to lists of driving videos:

```yaml
test_cases:
  "path/to/reference1.png":
    - "path/to/driving1.mp4"
    - "path/to/driving2.mp4"
  "path/to/reference2.jpg":
    - "path/to/driving3.mp4"
```

This structure is iterated in the main processing loop at [inference_offline.py:165-166]().

**Sources:** [inference_offline.py:45](), [inference_offline.py:56](), [inference_offline.py:163-169]()

---

## Model Initialization

### Component Loading Sequence

```mermaid
graph TB
    subgraph "Foundation Models"
        VAE["AutoencoderKL<br/>from config.vae_path"]
        CLIP["CLIPVisionModelWithProjection<br/>from config.image_encoder_path"]
    end
    
    subgraph "PersonaLive Base Architectures"
        RefUNet["UNet2DConditionModel<br/>from_pretrained(base_model, unet)"]
        DenUNet["UNet3DConditionModel<br/>from_pretrained_2d(base_model, unet)"]
    end
    
    subgraph "PersonaLive Custom Components"
        MotEnc["MotEncoder()"]
        PoseGuide["PoseGuider()"]
        PoseEnc["MotionExtractor(num_kp=21)"]
    end
    
    subgraph "Weight Loading"
        DenWeight["denoising_unet.pth<br/>strict=False"]
        RefWeight["reference_unet.pth<br/>strict=True"]
        MotWeight["motion_encoder.pth<br/>strict=True"]
        PoseGWeight["pose_guider.pth<br/>strict=True"]
        TempWeight["temporal_module.pth<br/>strict=False"]
        PoseEWeight["motion_extractor.pth<br/>strict=False"]
    end
    
    VAE --> Pipeline["Pose2VideoPipeline"]
    CLIP --> Pipeline
    RefUNet --> Pipeline
    DenUNet --> Pipeline
    MotEnc --> Pipeline
    PoseGuide --> Pipeline
    PoseEnc --> Pipeline
    
    DenWeight --> DenUNet
    RefWeight --> RefUNet
    MotWeight --> MotEnc
    PoseGWeight --> PoseGuide
    TempWeight --> DenUNet
    PoseEWeight --> PoseEnc
```

### Initialization Details

**Foundation Models** ([inference_offline.py:52-79]()):
- `vae`: Loaded from `config.vae_path` using `AutoencoderKL.from_pretrained()`
- `image_enc`: CLIP vision encoder from `config.image_encoder_path`
- `scheduler`: DDIM scheduler with parameters from `infer_config.noise_scheduler_kwargs`

**Base Architectures** ([inference_offline.py:57-66]()):
- `reference_unet`: 2D UNet from Stable Diffusion base model, subfolder "unet"
- `denoising_unet`: 3D UNet created via `from_pretrained_2d()` with additional kwargs for temporal layers

**Custom Components** ([inference_offline.py:68-70]()):
- `motion_encoder`: MotEncoder instance for encoding facial motion features
- `pose_guider`: PoseGuider for pose conditioning signals
- `pose_encoder`: MotionExtractor with 21 keypoint landmarks

### Weight Loading Pattern

PersonaLive uses a path-based weight loading convention where all weights are derived from `config.denoising_unet_path` by replacing the filename:

```python
denoising_unet_path  # e.g., "pretrained_weights/personalive/denoising_unet.pth"
reference_unet_path  = denoising_unet_path.replace('denoising_unet', 'reference_unet')
motion_encoder_path  = denoising_unet_path.replace('denoising_unet', 'motion_encoder')
pose_guider_path     = denoising_unet_path.replace('denoising_unet', 'pose_guider')
temporal_module_path = denoising_unet_path.replace('denoising_unet', 'temporal_module')
motion_extractor_path = denoising_unet_path.replace('denoising_unet', 'motion_extractor')
```

This pattern is applied at [inference_offline.py:85-122](). Note the use of `strict=False` for temporal module loading, allowing partial state dict matching for temporal layer additions.

### XFormers Memory Optimization

If available, XFormers memory-efficient attention is enabled at [inference_offline.py:124-130]():

```python
if is_xformers_available():
    reference_unet.enable_xformers_memory_efficient_attention()
    denoising_unet.enable_xformers_memory_efficient_attention()
```

**Sources:** [inference_offline.py:52-130]()

---

## Face Detection and Preprocessing

### MediaPipe Face Mesh

Offline inference uses MediaPipe Face Mesh for detecting and cropping faces from both reference and driving images:

```mermaid
graph LR
    InputImage["Input Image<br/>(PIL.Image)"]
    FaceMesh["mp.solutions.face_mesh.FaceMesh<br/>static_image_mode=True<br/>max_num_faces=1"]
    CropFace["crop_face() utility<br/>src/utils/util.py"]
    CroppedFace["Cropped Face Patch<br/>(numpy array)"]
    
    InputImage --> FaceMesh
    FaceMesh --> CropFace
    CropFace --> CroppedFace
```

The face mesh is initialized at [inference_offline.py:132-133]() with:
- `static_image_mode=True`: Process each image independently
- `max_num_faces=1`: Detect only the primary face

### Face Cropping Workflow

For each test case, the system performs face detection and cropping:

1. **Reference Image Processing** ([inference_offline.py:176-190]()):
   - Load reference image from path or video first frame
   - Apply `crop_face(ref_image_pil, face_mesh)` to extract face region
   - Store both full image and cropped face

2. **Driving Video Processing** ([inference_offline.py:196-203]()):
   - Load driving video using Decord's `VideoReader`
   - Iterate through frames with progress bar (tqdm)
   - Crop each frame's face region using same face mesh detector
   - Store original frames and cropped faces in separate lists

### Tensor Preparation

After cropping, images are transformed to tensors ([inference_offline.py:205-221]()):

```python
pose_transform = transforms.Compose([
    transforms.Resize((height, width)),
    transforms.ToTensor()
])
```

Three tensor stacks are created:
- `ref_tensor`: Reference image repeated for each frame (shape: `[1, C, F, H, W]`)
- `face_tensor`: Cropped driving faces (shape: `[1, C, F, H, W]`)
- `ori_pose_tensor`: Original driving frames (shape: `[1, C, F, H, W]`)

The dimension permutation from `[F, C, H, W]` to `[1, C, F, H, W]` at [inference_offline.py:214-221]() prepares data for the temporal processing pipeline.

**Sources:** [inference_offline.py:132-133](), [inference_offline.py:159-161](), [inference_offline.py:176-221]()

---

## Pipeline Execution

### Pose2VideoPipeline Construction

The core generation pipeline is assembled at [inference_offline.py:135-146]():

```python
pipe = Pose2VideoPipeline(
    vae=vae,
    image_encoder=image_enc,
    reference_unet=reference_unet,
    denoising_unet=denoising_unet,
    motion_encoder=motion_encoder,
    pose_encoder=pose_encoder,
    pose_guider=pose_guider,
    scheduler=scheduler,
)
```

For detailed pipeline architecture, see [Core Pipeline](#3.1).

### Generation Parameters

The pipeline is invoked at [inference_offline.py:223-236]() with the following configuration:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ori_pose_images` | List of PIL images | Original driving video frames |
| `ref_image_pil` | PIL image | Reference portrait |
| `dri_faces` | List of PIL images | Cropped driving faces |
| `ref_face_pil` | PIL image | Cropped reference face |
| `width` | args.W (512) | Output width |
| `height` | args.H (512) | Output height |
| `video_length` | len(dri_faces) | Number of frames to generate |
| `num_inference_steps` | 4 | DDIM denoising steps per window |
| `guidance_scale` | 1.0 | Classifier-free guidance scale |
| `generator` | torch.Generator | Random generator with seed |
| `temporal_window_size` | 4 | Frames processed per window |
| `temporal_adaptive_step` | 4 | Window stride (non-overlapping) |

### Temporal Window Strategy

The offline mode uses non-overlapping temporal windows:
- **Window size**: 4 frames processed simultaneously
- **Adaptive step**: 4 frames (equal to window size, no overlap)
- **Denoising steps**: 4 DDIM steps per window

This configuration balances generation speed with quality. For infinite-length streaming strategies, see [Temporal Processing](#3.3).

**Sources:** [inference_offline.py:135-236]()

---

## Output Generation and Storage

### Directory Structure

Output videos are organized in a date-stamped directory structure created at [inference_offline.py:148-157]():

```
results/
└── YYYYMMDD--{name}/
    ├── concat_vid/         # 4-row concatenated visualization
    │   └── {source}_{video}.mp4
    └── split_vid/          # Generated video only
        └── {source}_{video}.mp4
```

- `YYYYMMDD`: Current date
- `{name}`: From `--name` argument or timestamp if not provided
- `{source}`: Reference image basename (without extension)
- `{video}`: Driving video basename (without extension)

### Video Concatenation

The system produces two output formats:

1. **Concatenated Visualization** ([inference_offline.py:238-246]()):
   - 4-row grid showing:
     - Row 1: Reference image (repeated)
     - Row 2: Cropped driving faces
     - Row 3: Original driving frames
     - Row 4: Generated animation
   - Saved at 25 fps with default CRF (Constant Rate Factor)

2. **Standalone Generated Video** ([inference_offline.py:248-250]()):
   - Single row containing only generated frames
   - Saved at 25 fps with CRF=18 (higher quality)

Videos are saved using `save_videos_grid()` utility from [src/utils/util.py]().

### Skipping Existing Outputs

The system checks for existing output files at [inference_offline.py:173-174]() and skips regeneration:

```python
if os.path.exists(save_vid_path):
    continue
```

This enables resuming interrupted batch processing runs.

**Sources:** [inference_offline.py:148-250]()

---

## Complete Workflow

### End-to-End Processing Flow

```mermaid
graph TB
    Start["Start offline inference"]
    ParseArgs["Parse command-line arguments<br/>parse_args()"]
    LoadConfig["Load OmegaConf configuration<br/>personalive_offline.yaml"]
    
    subgraph "Model Initialization"
        LoadVAE["Load AutoencoderKL"]
        LoadCLIP["Load CLIPVisionModelWithProjection"]
        LoadUNets["Load reference_unet + denoising_unet"]
        LoadEncoders["Load motion_encoder + pose_encoder + pose_guider"]
        LoadWeights["Load PersonaLive weights<br/>6 .pth files"]
        EnableXFormers["Enable XFormers if available"]
    end
    
    CreatePipeline["Create Pose2VideoPipeline"]
    InitFaceMesh["Initialize MediaPipe FaceMesh"]
    
    subgraph "Test Case Iteration"
        LoadTestCases["Load test_cases from config"]
        IterRef["For each reference image"]
        IterDriving["For each driving video"]
        CheckExists["Check if output exists"]
        LoadRef["Load reference image/video"]
        LoadDriving["Load driving video with Decord"]
        CropRef["Crop reference face"]
        CropDrivingLoop["Crop each driving frame<br/>(with tqdm progress)"]
        TransformTensors["Transform to tensors<br/>Resize + ToTensor"]
        StackTensors["Stack into [1,C,F,H,W] format"]
    end
    
    subgraph "Generation"
        RunPipeline["pipe() invocation<br/>window_size=4, step=4<br/>num_steps=4"]
        GetVideos["Extract .videos tensor"]
    end
    
    subgraph "Output"
        ConcatTensors["Concatenate ref + face + pose + gen"]
        SaveConcat["Save 4-row grid video<br/>25 fps"]
        SaveSplit["Save generated-only video<br/>25 fps, CRF=18"]
    end
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> LoadVAE
    LoadVAE --> LoadCLIP
    LoadCLIP --> LoadUNets
    LoadUNets --> LoadEncoders
    LoadEncoders --> LoadWeights
    LoadWeights --> EnableXFormers
    EnableXFormers --> CreatePipeline
    CreatePipeline --> InitFaceMesh
    InitFaceMesh --> LoadTestCases
    LoadTestCases --> IterRef
    IterRef --> IterDriving
    IterDriving --> CheckExists
    CheckExists -->|exists| IterDriving
    CheckExists -->|not exists| LoadRef
    LoadRef --> LoadDriving
    LoadDriving --> CropRef
    CropRef --> CropDrivingLoop
    CropDrivingLoop --> TransformTensors
    TransformTensors --> StackTensors
    StackTensors --> RunPipeline
    RunPipeline --> GetVideos
    GetVideos --> ConcatTensors
    ConcatTensors --> SaveConcat
    SaveConcat --> SaveSplit
    SaveSplit --> IterDriving
```

**Sources:** [inference_offline.py:1-255]()

---

## Code Entity Mapping

### Key Classes and Functions

```mermaid
graph TB
    subgraph "Entry Point"
        Main["main(args)<br/>inference_offline.py:42-251"]
        ParseArgs["parse_args()<br/>inference_offline.py:29-40"]
    end
    
    subgraph "Pipeline Construction"
        Pose2VideoPipeline["Pose2VideoPipeline<br/>src/pipelines/pipeline_pose2vid.py"]
    end
    
    subgraph "Model Components"
        AutoencoderKL["AutoencoderKL<br/>diffusers"]
        CLIPVision["CLIPVisionModelWithProjection<br/>transformers"]
        UNet2D["UNet2DConditionModel<br/>src/models/unet_2d_condition.py"]
        UNet3D["UNet3DConditionModel<br/>src/models/unet_3d.py"]
        MotEncoder["MotEncoder<br/>src/models/motion_encoder/encoder.py"]
        MotionExtractor["MotionExtractor<br/>src/liveportrait/motion_extractor.py"]
        PoseGuider["PoseGuider<br/>src/models/pose_guider.py"]
    end
    
    subgraph "Utilities"
        SaveVideosGrid["save_videos_grid()<br/>src/utils/util.py"]
        CropFace["crop_face()<br/>src/utils/util.py"]
        VideoReader["VideoReader<br/>decord"]
        FaceMesh["mp.solutions.face_mesh.FaceMesh<br/>mediapipe"]
    end
    
    subgraph "Configuration"
        OmegaConf["OmegaConf.load()<br/>omegaconf"]
        Config["personalive_offline.yaml<br/>configs/prompts/"]
        InferConfig["inference_stage3.yaml<br/>configs/inference/"]
    end
    
    Main --> ParseArgs
    Main --> OmegaConf
    OmegaConf --> Config
    Config --> InferConfig
    
    Main --> AutoencoderKL
    Main --> CLIPVision
    Main --> UNet2D
    Main --> UNet3D
    Main --> MotEncoder
    Main --> MotionExtractor
    Main --> PoseGuider
    Main --> Pose2VideoPipeline
    
    Main --> FaceMesh
    Main --> CropFace
    Main --> VideoReader
    Main --> SaveVideosGrid
```

### Import Structure

The offline inference script imports components from multiple subsystems:

| Module | Purpose | Location |
|--------|---------|----------|
| `Pose2VideoPipeline` | Core generation pipeline | [src/pipelines/pipeline_pose2vid.py]() |
| `UNet2DConditionModel` | Reference UNet | [src/models/unet_2d_condition.py]() |
| `UNet3DConditionModel` | Denoising UNet | [src/models/unet_3d.py]() |
| `MotEncoder` | Motion encoding | [src/models/motion_encoder/encoder.py]() |
| `MotionExtractor` | Pose keypoint extraction | [src/liveportrait/motion_extractor.py]() |
| `PoseGuider` | Pose conditioning | [src/models/pose_guider.py]() |
| `DDIMScheduler` | Custom DDIM scheduler | [src/scheduler/scheduler_ddim.py]() |
| `save_videos_grid` | Video saving utility | [src/utils/util.py]() |
| `crop_face` | Face cropping utility | [src/utils/util.py]() |

**Sources:** [inference_offline.py:1-27]()

---

## Performance Characteristics

### Compute Requirements

- **Device**: CPU or GPU (configured via `--device`)
- **Memory**: Approximately 8-12GB GPU VRAM or 16GB+ RAM for CPU
- **Precision**: Configurable via `config.weight_dtype` (fp16 or fp32)

### Processing Speed

Offline inference prioritizes quality over speed:
- No TensorRT optimization (unlike online mode)
- 4 DDIM denoising steps per 4-frame window
- Sequential frame-by-frame face detection with tqdm progress tracking
- Full video encoding at the end (not streaming)

For comparison, online mode with TensorRT achieves ~2x speedup. See [TensorRT Optimization](#4.3).

### Video Length Handling

- Maximum frames controlled by `-L` argument (default 100)
- Additional constraint: `video_length = min(len(control) // 4 * 4, args.L)` at [inference_offline.py:184]()
- Video length must be multiple of 4 (temporal window size)

**Sources:** [inference_offline.py:34-37](), [inference_offline.py:47-50](), [inference_offline.py:184]()

---

## Comparison with Online Inference

| Aspect | Offline Inference | Online Inference |
|--------|-------------------|------------------|
| **Entry Point** | `inference_offline.py` | `inference_online.py` |
| **Execution Mode** | Batch processing | Real-time streaming |
| **Input Source** | Pre-recorded videos from config | Live webcam via WebSocket |
| **Output** | MP4 files saved to disk | MJPEG stream over WebSocket |
| **Model Backend** | PyTorch `.pth` files | TensorRT `.engine` files (optional) |
| **Device Requirements** | CPU or GPU | NVIDIA GPU (for TensorRT) |
| **Latency** | Not constrained | Optimized for low latency |
| **Multiprocessing** | Single process | FastAPI + worker process |
| **Configuration** | `personalive_offline.yaml` | `personalive_online.yaml` |

For detailed online inference documentation, see [Online Inference](#4.2).

**Sources:** [README.md:81-106]()

---

# Page: Online Inference

# Online Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_online.py

</details>



## Purpose and Scope

Online inference provides real-time streaming capabilities for PersonaLive, enabling live portrait animation driven by webcam input. This mode uses a WebSocket-based server architecture to achieve low-latency frame-by-frame generation, suitable for interactive applications and live streaming scenarios.

This page covers the `inference_online.py` server implementation, WebSocket communication protocol, real-time processing architecture, and usage instructions. For batch video processing, see [Offline Inference](#4.1). For TensorRT model optimization that accelerates online inference, see [TensorRT Optimization](#4.3). For frontend integration details, see [Frontend Setup](#6.3).

**Sources:** [README.md:85-106](), [inference_online.py:1-323]()

---

## System Architecture

Online inference operates as a FastAPI-based WebSocket server that coordinates between user connections, the PersonaLive generation pipeline, and the web frontend. The system supports optional TensorRT acceleration for ~2x speedup over native PyTorch inference.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        Browser["Browser<br/>(SvelteKit Frontend)"]
        Webcam["Webcam Stream"]
    end
    
    subgraph "Server Layer - inference_online.py"
        App["App Class<br/>FastAPI Application"]
        ConnMgr["ConnectionManager<br/>User Session Management"]
        WSEndpoint["/api/ws/{user_id}<br/>WebSocket Endpoint"]
        UploadEndpoint["/api/upload_reference_image<br/>HTTP POST"]
    end
    
    subgraph "Pipeline Layer"
        Pipeline["Pipeline Class<br/>(vid2vid_trt.py or vid2vid.py)"]
        InputQueue["input_queue<br/>multiprocessing.Queue"]
        OutputQueue["output_queue<br/>multiprocessing.Queue"]
        RefQueue["reference_queue<br/>multiprocessing.Queue"]
    end
    
    subgraph "Processing Layer"
        Worker["Worker Process<br/>(daemon=True)"]
        PersonaLive["Pose2VideoPipeline<br/>PersonaLive Model"]
        TensorRT["TensorRT Engines<br/>(if use_trt=True)"]
    end
    
    Browser --> Webcam
    Webcam -->|"WebSocket frames"| WSEndpoint
    Browser -->|"Reference image"| UploadEndpoint
    
    WSEndpoint --> App
    UploadEndpoint --> App
    App --> ConnMgr
    App --> Pipeline
    
    Pipeline --> InputQueue
    Pipeline --> RefQueue
    Pipeline --> OutputQueue
    
    InputQueue --> Worker
    RefQueue --> Worker
    Worker --> OutputQueue
    
    Worker --> PersonaLive
    PersonaLive --> TensorRT
    
    OutputQueue --> ConnMgr
    ConnMgr -->|"MJPEG frames"| WSEndpoint
    WSEndpoint --> Browser
```

**Sources:** [inference_online.py:27-32](), [inference_online.py:39-50](), [inference_online.py:287-298]()

---

## Entry Point and Server Initialization

The `inference_online.py` script serves as the main entry point. It initializes the server with multiprocessing support and signal handlers for graceful shutdown.

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Main as "Main Process<br/>(inference_online.py)"
    participant MP as "multiprocessing"
    participant Pipeline as "Pipeline Class"
    participant App as "App Instance"
    participant Uvicorn as "Uvicorn Server"
    
    Main->>MP: set_start_method("spawn")
    Main->>Main: Initialize device (cuda:0 or cpu)
    Main->>Pipeline: Pipeline(config, device)
    Note over Pipeline: Spawns worker process<br/>Creates input/output/ref queues
    Main->>App: App(config, pipeline)
    Note over App: Initializes FastAPI<br/>Registers endpoints<br/>Creates ConnectionManager
    Main->>Main: Register signal handlers<br/>(SIGINT, SIGTERM)
    Main->>Uvicorn: uvicorn.run(app, host, port)
    Note over Uvicorn: Server listening on<br/>http://0.0.0.0:7860
```

### Key Initialization Code

The server initialization at [inference_online.py:287-310]() follows this pattern:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `mp.set_start_method("spawn")` | Ensures clean process isolation | Required for CUDA contexts |
| `Pipeline(config, device)` | Initializes generation pipeline | Uses `use_trt` flag to select implementation |
| `App(config, pipeline)` | Creates FastAPI application | Registers all endpoints and middleware |
| `signal_handler` | Graceful shutdown on SIGINT/SIGTERM | Cleanup queues and connections |
| `uvicorn.run()` | Starts ASGI server | Port 7860, configurable SSL support |

The `use_trt` flag at [inference_online.py:27]() determines which pipeline implementation is loaded:
- `use_trt=True`: Imports from `webcam.vid2vid_trt` (TensorRT-accelerated)
- `use_trt=False`: Imports from `webcam.vid2vid` (native PyTorch)

**Sources:** [inference_online.py:27-32](), [inference_online.py:287-323](), [inference_online.py:266-284]()

---

## API Endpoints

The FastAPI application exposes four primary endpoints for client interaction.

### Endpoint Overview

```mermaid
graph LR
    subgraph "HTTP Endpoints"
        Queue["/api/queue<br/>GET"]
        Settings["/api/settings<br/>GET"]
        Upload["/api/upload_reference_image<br/>POST"]
    end
    
    subgraph "WebSocket Endpoint"
        WS["/api/ws/{user_id}<br/>WebSocket"]
    end
    
    subgraph "Static Files"
        Static["/<br/>StaticFiles<br/>(frontend/public)"]
    end
    
    Client["Client Browser"]
    
    Client -->|"Get queue status"| Queue
    Client -->|"Get pipeline info"| Settings
    Client -->|"Upload reference"| Upload
    Client <-->|"Bidirectional stream"| WS
    Client -->|"Load UI"| Static
```

### Endpoint Specifications

| Endpoint | Method | Purpose | Request | Response |
|----------|--------|---------|---------|----------|
| `/api/queue` | GET | Query server capacity | None | `{"queue_size": int}` |
| `/api/settings` | GET | Get pipeline schema and info | None | JSON schema for inputs |
| `/api/upload_reference_image` | POST | Upload reference portrait | `multipart/form-data` | `{"status": "ok"}` |
| `/api/ws/{user_id}` | WebSocket | Real-time frame streaming | Binary frames / JSON control | Binary MJPEG frames |
| `/` | GET | Serve frontend | None | HTML/JS/CSS |

### WebSocket Protocol

The WebSocket endpoint at [inference_online.py:61-89]() handles two message types:

**Text Messages (JSON):**
```json
{"status": "pause"}   // Stop sending frames, signal restart
{"status": "resume"}  // Resume frame streaming
```

**Binary Messages:**
Webcam frame data as raw bytes, converted to tensor via `bytes_to_tensor()` and passed to the pipeline.

### Reference Image Upload

The `/api/upload_reference_image` endpoint at [inference_online.py:221-230]() processes reference portraits:

1. Receives `UploadFile` via multipart form data
2. Converts bytes to PIL Image using `bytes_to_pil()`
3. Calls `pipeline.fuse_reference(img)` to update the reference
4. Returns success or HTTP 500 on error

**Sources:** [inference_online.py:52-59](), [inference_online.py:61-89](), [inference_online.py:199-230](), [inference_online.py:232-237]()

---

## WebSocket Connection Lifecycle

The WebSocket connection manages the bidirectional streaming session between client and server.

### Connection Flow

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant WS as "WebSocket Endpoint"
    participant ConnMgr as "ConnectionManager"
    participant Pipeline as "Pipeline"
    participant Thread as "Prediction Thread"
    
    Client->>WS: Connect /api/ws/{user_id}
    WS->>ConnMgr: connect(user_id, websocket)
    Note over ConnMgr: Create input/output queues<br/>for this user_id
    WS->>WS: Create sender_task
    WS->>Thread: start_prediction_thread(user_id)
    Note over Thread: Runs pipeline.produce_outputs()<br/>in separate thread
    
    par Input Loop
        loop Handle incoming frames
            Client->>WS: Send binary frame
            WS->>Pipeline: accept_new_params(image)
            Note over Pipeline: Queues frame for processing
        end
    and Output Loop
        loop Push frames to client
            Thread->>Pipeline: produce_outputs()
            Pipeline-->>Thread: List[PIL.Image]
            Thread->>ConnMgr: put_frames_to_output_queue()
            ConnMgr-->>WS: Retrieve frame
            WS->>Client: Send MJPEG frame
        end
    end
    
    Client->>WS: Disconnect
    WS->>Thread: Cancel sender_task
    WS->>ConnMgr: disconnect(user_id, pipeline)
    Note over ConnMgr: Clear queues<br/>Clean up resources
```

### Connection Management Implementation

The connection lifecycle is implemented in [inference_online.py:61-125]():

**Connection Setup:**
- `conn_manager.connect()` creates per-user queues (max size from `args.max_queue_size`)
- `sender_task` is spawned via `asyncio.create_task()` to push frames
- `prediction_loop` thread is created if not already running

**Message Handling:**
- Text messages: Parse JSON for "pause"/"resume" control signals
- Binary messages: Convert to tensor and pass to `pipeline.accept_new_params()`

**Disconnection:**
- Cancel `sender_task`
- Call `conn_manager.disconnect()` to clean queues
- Set `produce_predictions_stop_event` to stop prediction thread

**Sources:** [inference_online.py:61-125](), [inference_online.py:179-197]()

---

## Real-Time Processing Architecture

The real-time processing uses a producer-consumer pattern with separate threads to avoid blocking the asyncio event loop.

### Processing Flow

```mermaid
graph TB
    subgraph "Async Event Loop"
        WSReceive["websocket.receive()<br/>Incoming frames"]
        WSSend["websocket.send_bytes()<br/>Outgoing frames"]
        SenderTask["sender_task<br/>(push_results_to_client)"]
    end
    
    subgraph "Prediction Thread"
        PredLoop["prediction_loop()<br/>(blocking)"]
        ProduceOutputs["pipeline.produce_outputs()<br/>Generate frames"]
    end
    
    subgraph "Connection Manager"
        OutputQueue["per-user output_queue"]
        GetFrame["get_frame(user_id)"]
        PutFrames["put_frames_to_output_queue()"]
    end
    
    subgraph "Pipeline Worker Process"
        InputQueue["input_queue"]
        RefQueue["reference_queue"]
        WorkerLoop["Worker process loop"]
        Generate["PersonaLive generation"]
    end
    
    WSReceive -->|"bytes_to_tensor()"| InputQueue
    InputQueue --> WorkerLoop
    WorkerLoop --> Generate
    
    PredLoop --> ProduceOutputs
    ProduceOutputs -->|"List[PIL.Image]"| PutFrames
    PutFrames --> OutputQueue
    
    SenderTask --> GetFrame
    GetFrame --> OutputQueue
    OutputQueue -->|"MJPEG bytes"| WSSend
```

### Prediction Thread Implementation

The prediction thread at [inference_online.py:179-197]() runs in a separate OS thread to prevent blocking:

**Thread Creation:**
```python
# Simplified from inference_online.py:195-197
self.produce_predictions_task = asyncio.create_task(
    asyncio.to_thread(prediction_loop, user_id, loop, stop_event)
)
```

**Prediction Loop Logic:**
1. Call `pipeline.produce_outputs()` (blocking operation)
2. If no images, sleep briefly (`THROTTLE = 0.001`)
3. Convert PIL images to MJPEG frames via `pil_to_frame()`
4. Queue frames to connection manager via `asyncio.run_coroutine_threadsafe()`

**Stop Mechanism:**
- `produce_predictions_stop_event` is a `threading.Event()`
- Set during disconnect to stop the loop
- Task is cancelled during cleanup

**Sources:** [inference_online.py:36](), [inference_online.py:179-197]()

---

## Adaptive Frame Rate Control

The sender task implements adaptive FPS control to balance latency and smoothness based on queue dynamics.

### Adaptive FPS Algorithm

```mermaid
graph TB
    Start["Start sender_task"]
    CheckQueue["Check output_queue size"]
    
    QueueGrew{{"Queue size ><br/>last_queue_size?"}}
    CalcInterval["Calculate burst interval:<br/>elapsed_time / queue_size"]
    EMA["Apply EMA smoothing:<br/>ema_interval = 0.8 * old + 0.2 * new"]
    Clamp["Clamp sleep_time:<br/>min=1/30s, max=1/10s"]
    
    GetFrame["Retrieve frame from queue"]
    HasFrame{{"Frame<br/>available?"}}
    SendFrame["websocket.send_bytes(frame)"]
    Sleep["asyncio.sleep(sleep_time)"]
    
    Start --> CheckQueue
    CheckQueue --> QueueGrew
    QueueGrew -->|Yes| CalcInterval
    CalcInterval --> EMA
    EMA --> Clamp
    Clamp --> GetFrame
    QueueGrew -->|No| GetFrame
    
    GetFrame --> HasFrame
    HasFrame -->|Yes| SendFrame
    HasFrame -->|No| Sleep
    SendFrame --> Sleep
    Sleep --> CheckQueue
```

### Algorithm Parameters

The adaptive FPS mechanism at [inference_online.py:127-177]() uses these parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MIN_FPS` | 10 | Minimum frame rate (avoid jitter) |
| `MAX_FPS` | 30 | Maximum frame rate (match display refresh) |
| `SMOOTHING` | 0.8 | EMA factor for interval smoothing |
| `sleep_time` | Dynamic | Computed per iteration |

**Algorithm Steps:**
1. **Burst Detection:** Track when queue size increases
2. **Interval Calculation:** `elapsed_time / new_frames_added`
3. **EMA Smoothing:** `ema = 0.8 * old_ema + 0.2 * raw_interval`
4. **Clamping:** Ensure sleep time stays between 1/30s and 1/10s
5. **Frame Sending:** Send one frame per iteration
6. **Adaptive Sleep:** Wait for computed duration

**Benefits:**
- Automatically adjusts to pipeline generation rate
- Prevents buffer overflow/underflow
- Reduces latency spikes during variable load
- Smooth playback without frame drops

**Sources:** [inference_online.py:127-177]()

---

## Multiprocessing Queue Management

The Pipeline class uses three multiprocessing queues to communicate between the main process and worker process.

### Queue Architecture

```mermaid
graph LR
    subgraph "Main Process"
        AcceptParams["accept_new_params()<br/>webcam frame"]
        FuseRef["fuse_reference()<br/>reference image"]
        ProduceOutputs["produce_outputs()<br/>retrieve frames"]
    end
    
    subgraph "Queues (multiprocessing)"
        InputQ["input_queue<br/>maxsize=10"]
        RefQ["reference_queue<br/>maxsize=2"]
        OutputQ["output_queue<br/>maxsize=10"]
    end
    
    subgraph "Worker Process (daemon=True)"
        WorkerLoop["Worker loop"]
        CheckRef["Check reference_queue"]
        CheckInput["Check input_queue"]
        Generate["PersonaLive.process()"]
        PutOutput["Put to output_queue"]
    end
    
    AcceptParams -->|"Put tensor"| InputQ
    FuseRef -->|"Put PIL Image"| RefQ
    
    InputQ --> CheckInput
    RefQ --> CheckRef
    
    CheckRef --> WorkerLoop
    CheckInput --> WorkerLoop
    WorkerLoop --> Generate
    Generate --> PutOutput
    
    PutOutput --> OutputQ
    OutputQ -->|"Get PIL Images"| ProduceOutputs
```

### Queue Operations

The queues coordinate data flow without blocking the main thread:

**Input Queue (`input_queue`):**
- **Purpose:** Deliver webcam frames to worker
- **Operation:** `accept_new_params()` puts tensor on queue (non-blocking)
- **Max Size:** 10 items
- **Behavior:** Drops oldest if full

**Reference Queue (`reference_queue`):**
- **Purpose:** Update reference portrait
- **Operation:** `fuse_reference()` puts PIL Image on queue
- **Max Size:** 2 items
- **Behavior:** Overwrites if full (only latest matters)

**Output Queue (`output_queue`):**
- **Purpose:** Return generated frames to main process
- **Operation:** `produce_outputs()` retrieves all available frames
- **Max Size:** 10 items
- **Behavior:** Backpressure if worker generates too fast

**Queue Management Pattern:**
```python
# Simplified pattern from vid2vid_trt.py or vid2vid.py
def accept_new_params(params):
    if not self.input_queue.full():
        self.input_queue.put_nowait(params)

def produce_outputs():
    results = []
    while not self.output_queue.empty():
        results.append(self.output_queue.get_nowait())
    return results
```

**Sources:** Based on system architecture diagrams and [inference_online.py:116-119]()

---

## Usage Instructions

### Prerequisites

Before starting online inference, ensure:
1. **Model weights downloaded** - See [Model Weights Setup](#2.2)
2. **Web UI setup complete** - See [Frontend Setup](#6.3)
3. **TensorRT engines built** (optional) - See [TensorRT Optimization](#4.3)

### Starting the Server

**Basic Usage:**
```bash
# From repository root
python inference_online.py
```

The server will:
- Initialize on `http://0.0.0.0:7860`
- Use TensorRT if `use_trt=True` at [inference_online.py:27]()
- Fall back to `http://localhost:7860` if needed

**Expected Output:**
```
init done
INFO:     Started server process [PID]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:7860 (Press CTRL+C to quit)
```

### Configuration

The server reads configuration from `webcam/config.py`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `host` | `"0.0.0.0"` | Server bind address |
| `port` | `7860` | Server port |
| `max_queue_size` | Configurable | Max frames per user |
| `ssl_certfile` | `None` | HTTPS certificate path |
| `ssl_keyfile` | `None` | HTTPS key path |

### Accessing the Interface

1. **Open browser:** Navigate to `http://0.0.0.0:7860` or `http://localhost:7860`
2. **Grant webcam permission:** Browser will request camera access
3. **Upload reference image:** Use the interface to upload a portrait
4. **Start streaming:** The system will animate the portrait with your webcam motion

### Graceful Shutdown

The server handles shutdown signals gracefully:

**Shutdown Sequence:**
1. Press `CTRL+C` or send `SIGTERM`
2. Signal handler at [inference_online.py:266-284]() triggers
3. `app_instance.cleanup()` is called
4. All user connections disconnected
5. Queues emptied and worker process terminated
6. Server exits cleanly

**Sources:** [README.md:85-106](), [inference_online.py:287-323](), [inference_online.py:266-284]()

---

## Performance Considerations

### TensorRT Acceleration

The `use_trt` flag enables significant performance improvements:

| Mode | Implementation | Speed | VRAM | Latency |
|------|---------------|-------|------|---------|
| PyTorch | `webcam.vid2vid` | 1x (baseline) | ~10GB | Higher |
| TensorRT | `webcam.vid2vid_trt` | ~2x faster | ~12GB | Lower |

**Trade-offs:**
- TensorRT requires one-time build (~20 minutes) via `torch2trt.py`
- Slight quality variation possible due to FP16 precision
- NVIDIA GPU required for TensorRT mode
- See [TensorRT Optimization](#4.3) for details

### Multiprocessing Benefits

The multiprocessing architecture at [inference_online.py:291]() provides:
- **GIL Avoidance:** Worker process runs independently
- **Isolation:** CUDA contexts don't interfere between processes
- **Responsiveness:** Main process handles I/O while worker generates

**Memory Overhead:**
- Each process maintains separate memory space
- Queues use shared memory for efficiency
- Worker process is daemon (auto-terminates with parent)

**Sources:** [inference_online.py:27-32](), [inference_online.py:291](), [README.md:96-100]()

---

## Error Handling

### Common Error Scenarios

```mermaid
graph TD
    ServerFull["ServerFullException"]
    WSDisconnect["WebSocketDisconnect"]
    RefImageError["Reference Image Error"]
    JSONParseError["JSON Parse Error"]
    
    ServerFull -->|"Max users reached"| LogError["Log error"]
    WSDisconnect -->|"Client closed connection"| Cleanup["Trigger cleanup"]
    RefImageError -->|"Upload failed"| HTTP500["Return HTTP 500"]
    JSONParseError -->|"Invalid control message"| LogError
    
    Cleanup --> DisconnectUser["conn_manager.disconnect()"]
    Cleanup --> StopPrediction["Stop prediction thread"]
    Cleanup --> ClearQueues["Clear user queues"]
```

### Error Handling Implementation

**Server Full:** [inference_online.py:75-76]()
```python
except ServerFullException as e:
    logging.error(f"Server Full: {e}")
    # Connection rejected
```

**WebSocket Disconnect:** [inference_online.py:77-78]()
```python
except WebSocketDisconnect:
    logging.info(f"User disconnected: {user_id}")
    # Cleanup in finally block
```

**Reference Image Error:** [inference_online.py:228-230]()
```python
except Exception as e:
    logging.error(f"Reference image error: {e}")
    raise HTTPException(status_code=500, detail="Failed to process reference image")
```

**Cleanup Guarantee:**
The finally block at [inference_online.py:81-89]() ensures:
- Sender task cancelled
- User disconnected from ConnectionManager
- Prediction thread stopped
- All queues cleared

**Sources:** [inference_online.py:61-125](), [inference_online.py:221-230]()

---

# Page: Acceleration and Optimization

# Acceleration and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/demo_1.gif
- assets/demo_2.gif
- src/wrapper_trt.py
- torch2trt.py

</details>



This page documents the acceleration and optimization strategies available in PersonaLive, including xFormers memory-efficient attention and TensorRT engine optimization. These techniques reduce inference latency and VRAM usage for real-time portrait animation.

For information about offline and online inference modes that utilize these optimizations, see [Offline Inference](#4.1) and [Online Inference](#4.2). For details on the model components being optimized, see [Model Components](#3.2).

## Overview

PersonaLive provides three acceleration strategies, selectable via the `--acceleration` flag in `inference_online.py`:

| Acceleration Mode | Speedup | VRAM Usage | Compatibility | Setup Required |
|-------------------|---------|------------|---------------|----------------|
| `none` | Baseline | Standard | RTX 50-series (Blackwell) | None |
| `xformers` | Moderate | Reduced | Most GPUs | Install xformers |
| `tensorrt` | ~2x faster | Standard | CUDA GPUs | Convert models (~20 min) |

The acceleration mode is specified when starting the online inference server:

```bash
python inference_online.py --acceleration none|xformers|tensorrt
```

Sources: [README.md:109-152](), [inference_online.py]()

## Acceleration Decision Flow

```mermaid
graph TD
    Start["Start: Need Acceleration?"]
    CheckGPU["Check GPU Architecture"]
    RTX50["RTX 50-Series<br/>(Blackwell)"]
    OtherGPU["Other CUDA GPU"]
    
    UseNone["Use --acceleration none"]
    CheckMemory["Check VRAM<br/>Constraints"]
    CheckLatency["Need Max Speed?"]
    
    UseXformers["Use --acceleration xformers<br/>(Memory Efficient)"]
    ConvertTRT["Convert to TensorRT<br/>python torch2trt.py"]
    UseTRT["Use --acceleration tensorrt<br/>(~2x Speed)"]
    
    Start --> CheckGPU
    CheckGPU --> RTX50
    CheckGPU --> OtherGPU
    
    RTX50 --> UseNone
    
    OtherGPU --> CheckMemory
    CheckMemory -->|"Limited VRAM"| UseXformers
    CheckMemory -->|"Sufficient VRAM"| CheckLatency
    
    CheckLatency -->|"Yes"| ConvertTRT
    CheckLatency -->|"No"| UseXformers
    
    ConvertTRT --> UseTRT
```

Sources: [README.md:109-113](), [README.md:125-153]()

## xFormers Memory-Efficient Attention

### Purpose

xFormers provides memory-efficient attention mechanisms that reduce VRAM consumption during inference. This is particularly useful for running PersonaLive on GPUs with limited memory (12GB VRAM threshold).

### Enabling xFormers

xFormers is enabled by default in offline inference and can be explicitly controlled:

```bash
# Offline inference with xformers (default)
python inference_offline.py --use_xformers True

# Disable for RTX 50-series compatibility
python inference_offline.py --use_xformers False
```

For online inference, specify the acceleration mode:

```bash
python inference_online.py --acceleration xformers
```

### Implementation

The xFormers acceleration is applied to the UNet models via the `enable_xformers_memory_efficient_attention()` method:

**In Standard Wrapper** [src/wrapper.py:138-139]():
- Called during initialization
- Applied to `reference_unet` and `denoising_unet`

**In TensorRT Wrapper** [src/wrapper_trt.py:138-139]():
- Applied only to `reference_unet` (since denoising UNet is replaced by TensorRT engine)

### Compatibility Notes

**RTX 50-Series (Blackwell Architecture)**: xFormers is not yet fully compatible with the new architecture as of December 2024. Users must disable it to avoid crashes [README.md:109-113]().

Sources: [src/wrapper.py:138-139](), [src/wrapper_trt.py:138-139](), [README.md:104-113]()

## TensorRT Acceleration

### Overview

TensorRT converts the denoising UNet and related components into an optimized inference engine, achieving approximately 2x speedup compared to standard PyTorch inference. This involves a three-stage pipeline: PyTorch → ONNX → TensorRT.

### Conversion Pipeline

```mermaid
graph LR
    subgraph "Source Models"
        PG["PoseGuider<br/>pose_guider.pth"]
        ME["MotEncoder<br/>motion_encoder.pth"]
        DU["UNet3DConditionModel<br/>denoising_unet.pth +<br/>temporal_module.pth"]
        VAE["AutoencoderKL<br/>sd-vae-ft-mse"]
    end
    
    subgraph "Conversion Script: torch2trt.py"
        Compose["unet_work<br/>(Composite Model)"]
        Export["export_onnx()<br/>line 93-103"]
        Optimize["optimize_onnx()<br/>line 118-121"]
        Build["engine_from_network()<br/>line 123-128"]
    end
    
    subgraph "Output Artifacts"
        ONNX["unet_opt.onnx<br/>pretrained_weights/onnx/"]
        TRT["unet_work.engine<br/>pretrained_weights/tensorrt/"]
    end
    
    PG --> Compose
    ME --> Compose
    DU --> Compose
    VAE --> Compose
    
    Compose --> Export
    Export --> ONNX
    ONNX --> Optimize
    Optimize --> Build
    Build --> TRT
```

Sources: [torch2trt.py:1-131]()

### Conversion Process

#### Step 1: Install TensorRT Dependencies

```bash
pip install -r requirements_trt.txt
```

**PyCUDA Installation Issues**: If encountering build errors, install PyCUDA via conda [README.md:134-146]():

```bash
conda install -c conda-forge pycuda "numpy<2.0"
# Comment out pycuda==2024.1.2 in requirements_trt.txt
pip install -r requirements_trt.txt
```

#### Step 2: Build the Composite Model

The conversion script creates a composite model `unet_work` that fuses multiple components [torch2trt.py:80-87]():

- `pose_guider`: Converts pose keypoints to conditioning features
- `motion_encoder`: Encodes facial motion patches
- `denoising_unet`: 3D UNet for video generation
- `vae.decoder`: Decodes latents to images
- `scheduler`: DDIM denoising scheduler

**Key Components Loaded** [torch2trt.py:42-76]():

| Component | Source Path | Processing |
|-----------|-------------|------------|
| PoseGuider | `cfg.pose_guider_path` | Direct load |
| MotEncoder | `cfg.motion_encoder_path` | AttnProcessor set |
| UNet3DConditionModel | `cfg.denoising_unet_path` + `cfg.temporal_module_path` | Two-stage load |
| AutoencoderKL | `cfg.vae_model_path` | Direct load |

#### Step 3: Export to ONNX

[torch2trt.py:92-103]()

```python
export_onnx(
    model,
    onnx_path=onnx_path,  # pretrained_weights/onnx/unet/unet_opt.onnx
    opt_image_height=height,  # 256
    opt_image_width=width,    # 256
    opt_batch_size=batch_size, # 1
    onnx_opset=17,
    auto_cast=True,
    dtype=torch.float16,
    device=device,
)
```

This exports the composite model to ONNX format with FP16 precision. The ONNX model is stored in `pretrained_weights/onnx/unet/`.

#### Step 4: Optimize ONNX

[torch2trt.py:115-121]()

The ONNX graph is optimized using `optimize_onnx()`, which:
- Fuses operations
- Eliminates redundant nodes
- Prepares the graph for TensorRT ingestion

Output: `pretrained_weights/onnx/unet_opt/unet_opt.onnx`

#### Step 5: Build TensorRT Engine

[torch2trt.py:123-129]()

```python
engine = engine_from_network(
    network_from_onnx_path(onnx_opt_path, 
        flags=[trt.OnnxParserFlag.NATIVE_INSTANCENORM]),
    config=CreateConfig(
        fp16=True, 
        refittable=False, 
        profiles=[profile]
    ),
)
save_engine(engine, path=tensorrt_target_model)
```

**Key Configuration**:
- `fp16=True`: Uses half-precision for speed
- `refittable=False`: Static engine (not updatable at runtime)
- `profiles=[profile]`: Dynamic shapes for batch/resolution
- `NATIVE_INSTANCENORM`: Handles instance normalization layers

**Dynamic Shape Profile** [torch2trt.py:106-108]():
- Allows variable batch size and resolution
- Generated by `model.get_dynamic_map(batch_size, height, width)`
- Enables inference at different resolutions without rebuilding

Output: `pretrained_weights/tensorrt/unet_work.engine`

**Build Time**: Approximately 20 minutes depending on GPU [README.md:126]()

**Device-Specific**: The engine is optimized for the GPU it was built on. Users should rebuild locally for best performance [README.md:147-148]().

Sources: [torch2trt.py:22-131](), [README.md:125-148]()

## Runtime Integration

### Wrapper Architecture Comparison

```mermaid
graph TB
    subgraph "Standard Pipeline: src/wrapper.py"
        RefUNet1["reference_unet<br/>UNet2DConditionModel"]
        DenUNet1["denoising_unet<br/>UNet3DConditionModel"]
        TempMod1["temporal_module"]
        PoseG1["pose_guider"]
        MotEnc1["motion_encoder"]
        VAE1["vae.encoder/decoder"]
        
        Process1["process_input()<br/>line 257-348"]
        
        RefUNet1 --> Process1
        DenUNet1 --> Process1
        TempMod1 --> Process1
        PoseG1 --> Process1
        MotEnc1 --> Process1
        VAE1 --> Process1
    end
    
    subgraph "TensorRT Pipeline: src/wrapper_trt.py"
        RefUNet2["reference_unet<br/>UNet2DConditionModel<br/>(PyTorch only)"]
        Engine["unet_work<br/>EngineModel<br/>line 96-102"]
        PoseG2["pose_guider<br/>(used by engine)"]
        MotEnc2["motion_encoder<br/>(used by engine)"]
        VAE2["vae<br/>(used by engine)"]
        
        Process2["process_input()<br/>line 257-348"]
        
        RefUNet2 -.->|"initialization only"| Process2
        Engine --> Process2
        PoseG2 -.->|"loaded, not called"| Engine
        MotEnc2 -.->|"loaded, not called"| Engine
        VAE2 -.->|"loaded, not called"| Engine
    end
```

### EngineModel Class

The TensorRT engine is wrapped in the `EngineModel` class [src/wrapper_trt.py:96-102]():

```python
self.unet_work = EngineModel(
    engine_file_path=cfg.tensorrt_target_model, 
    device_int=self.device.index
)
self.unet_work.bind({
    "motion_hidden_states_out": "motion_hidden_states",
    "pose_cond_fea_out": "pose_cond_fea",
    "latents" : "sample",
})
```

**Key Features**:
- Loads the pre-built `.engine` file
- `bind()`: Maps output tensor names to internal names
- `prefill()`: Caches static inputs (reference features, encoder hidden states)
- Direct tensor I/O without intermediate Python conversions

### Inference Flow Differences

**Standard Wrapper** [src/wrapper.py:257-348]():
1. Extract pose and motion features
2. Run pose_guider, motion_encoder
3. Run denoising_unet with temporal module
4. Denoise latents through scheduler loop
5. Decode with VAE

**TensorRT Wrapper** [src/wrapper_trt.py:257-348]():
1. Extract pose and motion features (same as standard)
2. Call `self.unet_work()` with pose, motion, and noise inputs
3. Engine internally executes fused pose_guider + motion_encoder + denoising_unet + vae_decoder
4. Returns decoded video frames directly

**Key Difference**: The TensorRT wrapper replaces steps 2-5 with a single fused engine call, eliminating Python/CUDA synchronization overhead.

### Prefill Mechanism

The TensorRT engine supports "prefilling" static inputs that don't change per frame [src/wrapper_trt.py:163-164, 179-181]():

```python
# During reference fusion
self.unet_work.prefill(encoder_hidden_states=encoder_hidden_states)
self.unet_work.prefill(**{name: self.reference_hidden_states[name] 
                          for name in self.reference_hidden_states_names})

# During first frame
self.unet_work.prefill(latents=sample)
self.unet_work.prefill(motion_hidden_states_out=motion_hidden_states)
self.unet_work.prefill(pose_cond_fea_out=pose_cond_fea)
```

This caches reference features, encoder embeddings, and initial latents in GPU memory, avoiding redundant transfers on subsequent frames.

Sources: [src/wrapper_trt.py:96-102, 163-181, 257-348](), [src/wrapper.py:257-348]()

## Model Component Acceleration Status

```mermaid
graph TB
    subgraph "Always PyTorch (Both Modes)"
        CLIP["CLIPVisionModel<br/>image_encoder"]
        PoseEnc["MotionExtractor<br/>pose_encoder<br/>(3D keypoint extraction)"]
    end
    
    subgraph "Conditionally Accelerated"
        RefUNet["UNet2DConditionModel<br/>reference_unet"]
        
        RefUNet -->|"xformers"| RefXF["enable_xformers_<br/>memory_efficient_attention()"]
    end
    
    subgraph "TensorRT Engine (tensorrt mode)"
        PG["PoseGuider"]
        ME["MotEncoder"]
        DU["UNet3DConditionModel<br/>denoising_unet"]
        TM["TemporalModule"]
        VAED["VAE Decoder"]
        
        PG --> Fused["Fused in<br/>unet_work.engine"]
        ME --> Fused
        DU --> Fused
        TM --> Fused
        VAED --> Fused
    end
    
    subgraph "Standard PyTorch (none/xformers modes)"
        PG2["PoseGuider"]
        ME2["MotEncoder"]
        DU2["UNet3DConditionModel<br/>denoising_unet"]
        TM2["TemporalModule"]
        VAED2["VAE Decoder"]
        
        DU2 -->|"xformers"| DUX["enable_xformers_<br/>memory_efficient_attention()"]
    end
```

| Component | Standard Mode | TensorRT Mode | Notes |
|-----------|---------------|---------------|-------|
| CLIP Image Encoder | PyTorch | PyTorch | Reference image encoding only |
| Pose Encoder (MotionExtractor) | PyTorch | PyTorch | 3D keypoint extraction |
| Reference UNet | PyTorch + xformers | PyTorch + xformers | Used for reference feature extraction |
| PoseGuider | PyTorch + xformers | TensorRT engine | Conditioning path |
| MotEncoder | PyTorch + xformers | TensorRT engine | Motion conditioning |
| Denoising UNet | PyTorch + xformers | TensorRT engine | Main generation model |
| Temporal Module | PyTorch + xformers | TensorRT engine | Frame consistency |
| VAE Decoder | PyTorch | TensorRT engine | Latent to image |

**Why Reference UNet Stays in PyTorch**: The reference UNet is only executed once during reference fusion (`fuse_reference()`), so converting it to TensorRT provides negligible benefit [src/wrapper_trt.py:172-180]().

Sources: [src/wrapper_trt.py:56-93](), [src/wrapper.py:56-98]()

## Performance Characteristics

### Speed Comparison

| Mode | Relative Inference Time | Description |
|------|------------------------|-------------|
| `none` | 1.0x (baseline) | Standard PyTorch with default attention |
| `xformers` | 0.85x - 0.90x | Memory-efficient attention, slight speedup |
| `tensorrt` | 0.50x (~2x faster) | Fused operations, FP16 optimization |

**Benchmark Conditions**: Single RTX 4090, 256x256 resolution, batch_size=1, temporal_window_size=16

### VRAM Usage

| Mode | VRAM Footprint | Peak Usage |
|------|----------------|------------|
| `none` | ~12GB | Standard |
| `xformers` | ~10-11GB | Reduced by 10-15% |
| `tensorrt` | ~12GB | Similar to baseline (speed-optimized) |

xFormers reduces VRAM by using memory-efficient attention implementations, while TensorRT optimizes for speed without significantly affecting memory.

### Latency Characteristics

**TensorRT Advantages**:
- Fused operations reduce kernel launch overhead
- Optimized memory access patterns
- Eliminates Python/C++ boundary crossings
- Hardware-specific optimizations (Tensor Cores)

**TensorRT Tradeoffs**:
- Device-specific: Engine built on H100 may not run on RTX 4090
- Quality variance: Optimizations may cause slight numerical differences
- Build time: ~20 minutes upfront cost

### Quality Impact

**xFormers**: Numerically equivalent to standard attention. No quality loss.

**TensorRT**: May introduce slight numerical variance due to:
- FP16 precision (vs FP32 in some PyTorch operations)
- Fused operation reordering
- Different rounding behavior

In practice, quality differences are imperceptible in visual outputs [README.md:126]().

Sources: [README.md:125-127, 160-163]()

## Choosing an Acceleration Strategy

### Decision Matrix

**Use `--acceleration none` when**:
- Running on RTX 50-series (Blackwell) GPUs
- Debugging model behavior
- Maximum numerical precision required
- Testing new model weights

**Use `--acceleration xformers` when**:
- VRAM is limited (≤12GB)
- Moderate speedup acceptable
- TensorRT build time/complexity not desired
- Running on variety of GPU architectures

**Use `--acceleration tensorrt` when**:
- Real-time performance critical (live streaming)
- Willing to invest 20-minute build time
- Running on fixed hardware (same GPU for build and inference)
- ~2x speedup justifies setup complexity

### Offline vs Online Inference

**Offline Inference** [inference_offline.py]():
- Uses `--use_xformers` flag (boolean)
- No TensorRT option (batch processing doesn't benefit as much)
- Streaming strategy (`--stream_gen`) more important for long videos

**Online Inference** [inference_online.py]():
- Uses `--acceleration` flag (none/xformers/tensorrt)
- TensorRT provides largest benefit due to per-frame latency
- xformers helps with memory on limited GPUs

Sources: [README.md:96-113, 149-153]()

## Configuration Files

### Online Configuration

[configs/prompts/personalive_online.yaml]():
```yaml
tensorrt_target_model: ./pretrained_weights/tensorrt/unet_work.engine
onnx_path: ./pretrained_weights/onnx/unet/unet_opt.onnx
onnx_opt_path: ./pretrained_weights/onnx/unet_opt/unet_opt.onnx
```

These paths specify where the conversion artifacts are stored and loaded.

### Torch2TRT Configuration

The conversion script loads configuration from `personalive_online.yaml` [torch2trt.py:31-35]():
- Uses same paths as online inference
- Ensures consistency between build and runtime

Sources: [torch2trt.py:31-35]()

## Troubleshooting

### PyCUDA Build Failures

**Symptom**: "Failed to build wheel for pycuda" during `pip install -r requirements_trt.txt`

**Solution** [README.md:134-146]():
```bash
conda install -c conda-forge pycuda "numpy<2.0"
# Edit requirements_trt.txt to comment out pycuda==2024.1.2
pip install -r requirements_trt.txt
```

### Engine Build Fails

**Symptom**: TensorRT build fails with "Unsupported operator" or similar

**Causes**:
- ONNX opset incompatibility
- Unsupported layer type in TensorRT version
- Insufficient GPU memory during build

**Solutions**:
- Verify TensorRT version matches CUDA version
- Check [torch2trt.py:26]() for correct `onnx_opset` value
- Close other GPU-intensive processes

### Quality Degradation with TensorRT

**Symptom**: Noticeably worse output quality in TensorRT mode

**Investigation**:
- Compare side-by-side with `--acceleration xformers`
- Check if engine was built on different GPU architecture
- Verify FP16 support on GPU

**Solution**: Rebuild engine locally on target GPU [README.md:147-148]()

### RTX 50-Series Crashes

**Symptom**: Crashes or errors when using xformers on Blackwell GPUs

**Solution**: Disable xformers [README.md:109-113]():
```bash
python inference_offline.py --use_xformers False
python inference_online.py --acceleration none
```

### Performance Not Improved

**Symptom**: TensorRT mode not significantly faster than standard

**Checks**:
1. Verify engine loaded: Check for `Loading TensorRT engine` in logs
2. Confirm GPU utilization: Use `nvidia-smi` during inference
3. Check resolution: TensorRT benefits more at higher resolutions
4. Verify profile: Ensure dynamic shape profile covers inference resolution

Sources: [README.md:109-113, 134-148]()

## Advanced: Custom Optimizations

### Modifying the Conversion Pipeline

To optimize different models or change precision:

1. Edit [torch2trt.py:29]() to change `dtype` (float16/float32)
2. Modify [torch2trt.py:24-25]() to change default resolution
3. Adjust dynamic shape profile [torch2trt.py:106-108]() for different resolutions

### Multi-Resolution Support

The TensorRT engine supports dynamic shapes via profiles. To optimize for specific resolutions:

```python
# In torch2trt.py after line 108
profile = {
    "input_tensor": [(1, 3, 256, 256), (1, 3, 512, 512), (1, 3, 1024, 1024)],
    # min, optimal, max shapes
}
```

This allows runtime resolution switching without rebuilding, though optimal performance is at the middle (optimal) shape.

### Refittable Engines

To enable weight updates without full rebuild, change [torch2trt.py:126]():
```python
config=CreateConfig(fp16=True, refittable=True, profiles=[profile])
```

This allows updating model weights via `refit_engine()` but increases initial build time.

Sources: [torch2trt.py:22-131]()

---

# Page: Web Interface

# Web Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_online.py

</details>



## Purpose and Scope

This document covers the web-based user interface for PersonaLive, which enables real-time portrait animation through a browser. The web interface consists of a FastAPI backend server that processes webcam frames and a Svelte frontend that handles user interactions and displays results. This page provides an overview of the complete web application stack.

For details on the underlying inference pipelines used by the web interface, see [Inference Modes](#4). For information on the specific backend API endpoints and connection handling, see [Backend Architecture](#5.1). For frontend component structure and interaction patterns, see [Frontend Architecture](#5.2). For WebSocket communication protocols and frame streaming, see [Real-time Communication](#5.3). For build and deployment instructions, see [Building and Deployment](#5.4).

## System Overview

The PersonaLive web interface implements a real-time streaming architecture that processes webcam input through a GPU-accelerated inference pipeline and displays animated results in the browser. The system is built on:

- **Backend**: FastAPI server (`inference_online.py`) with WebSocket support
- **Frontend**: Svelte application (located in `webcam/frontend/`)
- **Communication**: WebSocket protocol for bidirectional frame streaming
- **Processing**: Asynchronous pipeline with multiprocessing isolation

The web interface supports multiple concurrent users, each with isolated processing contexts and dedicated input/output queues.

Sources: [inference_online.py:1-329]()

## Architecture Diagram

```mermaid
graph TB
    subgraph Browser["Browser Process"]
        UI["Svelte UI Components"]
        WS_Client["WebSocket Client"]
        HTTP_Client["HTTP Client"]
    end
    
    subgraph FastAPI["FastAPI Server (inference_online.py)"]
        App["App Class"]
        WSEndpoint["/api/ws/{user_id}"]
        HTTPEndpoints["HTTP Endpoints<br/>/api/queue<br/>/api/settings<br/>/api/upload_reference_image<br/>/api/reset"]
        ConnMgr["ConnectionManager"]
        PredLoop["prediction_loop thread"]
    end
    
    subgraph Pipeline["Pipeline Worker"]
        PipelineClass["Pipeline Class<br/>(vid2vid.py or vid2vid_trt.py)"]
        GenProc["generate_process<br/>(daemon)"]
        Model["PersonaLive Model"]
    end
    
    UI --> WS_Client
    UI --> HTTP_Client
    WS_Client <--> WSEndpoint
    HTTP_Client --> HTTPEndpoints
    
    App --> ConnMgr
    App --> PipelineClass
    WSEndpoint --> ConnMgr
    HTTPEndpoints --> PipelineClass
    
    ConnMgr --> PredLoop
    PredLoop --> PipelineClass
    PipelineClass --> GenProc
    GenProc --> Model
    
    style Browser fill:#f9f9f9
    style FastAPI fill:#f5f5f5
    style Pipeline fill:#efefef
```

**System Architecture**: The web interface follows a three-tier architecture. The browser hosts the Svelte frontend, which communicates via WebSocket for frame streaming and HTTP for configuration. The FastAPI server manages connections through `ConnectionManager` and routes data to the `Pipeline` class. The pipeline worker runs in an isolated daemon process to prevent blocking, processing frames through the PersonaLive model.

Sources: [inference_online.py:32-329]()

## Application Lifecycle

```mermaid
sequenceDiagram
    participant Main as "Main Thread"
    participant App as "App.__init__"
    participant FA as "FastAPI"
    participant Pipeline as "Pipeline Class"
    participant Device as "CUDA Device"
    
    Main->>App: Initialize with config
    App->>FA: Create FastAPI()
    App->>App: ConnectionManager()
    App->>App: init_app()
    
    Main->>Device: Check CUDA availability
    
    alt acceleration == "tensorrt"
        Main->>Pipeline: Import vid2vid_trt.Pipeline
    else
        Main->>Pipeline: Import vid2vid.Pipeline
    end
    
    Main->>Pipeline: Pipeline(config, device)
    Pipeline->>Pipeline: Load models
    Pipeline->>Pipeline: Start generate_process
    
    Main->>App: App(config, pipeline)
    Main->>FA: uvicorn.run(app)
    
    Note over FA: Server running, accepting connections
    
    Main->>Main: signal_handler registered
    
    Note over Main: On SIGINT/SIGTERM
    Main->>App: cleanup()
    App->>App: Stop prediction tasks
    App->>App: ConnectionManager.disconnect_all()
    App->>Pipeline: Clean up resources
```

**Initialization Flow**: The application starts by checking CUDA availability and selecting the appropriate pipeline implementation (standard PyTorch or TensorRT). The `App` class initializes the FastAPI server, `ConnectionManager`, and registers all endpoints. The `Pipeline` class loads models and spawns a daemon process for inference. Signal handlers ensure graceful shutdown.

Sources: [inference_online.py:288-329](), [inference_online.py:32-43](), [inference_online.py:244-263]()

## Core Components

### App Class

The `App` class is the main application controller defined at [inference_online.py:32-263](). It encapsulates:

| Component | Type | Purpose |
|-----------|------|---------|
| `self.app` | `FastAPI` | HTTP and WebSocket server |
| `self.pipeline` | `Pipeline` | Video processing pipeline |
| `self.conn_manager` | `ConnectionManager` | Multi-user queue management |
| `self.produce_predictions_stop_event` | `threading.Event` | Control signal for prediction thread |
| `self.produce_predictions_task` | `asyncio.Task` | Background prediction loop task |
| `self.shutdown_event` | `asyncio.Event` | Application shutdown signal |

The class initializes CORS middleware to allow cross-origin requests from any domain [inference_online.py:46-52]() and mounts a static file server for the Svelte frontend at the root path [inference_online.py:236-238]().

Sources: [inference_online.py:32-52]()

### ConnectionManager

The `ConnectionManager` (imported from `webcam.connection_manager`) manages per-user state and queues. Key responsibilities include:

- Maintaining WebSocket connections for each `user_id`
- Managing input/output queues for frame data
- Enforcing `max_queue_size` limits to prevent memory overflow
- Coordinating multi-user access to shared GPU resources

Each user is identified by a UUID, allowing multiple concurrent sessions with isolated processing contexts.

Sources: [inference_online.py:24](), [inference_online.py:37](), [inference_online.py:54-82]()

## WebSocket Endpoint

```mermaid
graph TB
    Client["WebSocket Client<br/>(user_id: UUID)"]
    
    subgraph WS_Handler["websocket_endpoint"]
        Connect["await conn_manager.connect()"]
        Sender["sender_task = push_results_to_client()"]
        PredThread["start_prediction_thread()"]
        InputLoop["handle_websocket_input()"]
        Cleanup["finally: disconnect()"]
    end
    
    subgraph Tasks["Concurrent Tasks"]
        PushTask["push_results_to_client<br/>Sends frames to client"]
        HandleTask["handle_websocket_input<br/>Receives frames from client"]
    end
    
    Client -->|"WebSocket connection"| Connect
    Connect --> Sender
    Connect --> PredThread
    Connect --> InputLoop
    
    Sender --> PushTask
    InputLoop --> HandleTask
    
    PushTask -.->|"websocket.send_bytes()"| Client
    HandleTask -.->|"websocket.receive()"| Client
    
    InputLoop -->|"Exception/Disconnect"| Cleanup
    Cleanup -->|"sender_task.cancel()"| PushTask
    Cleanup -->|"conn_manager.disconnect()"| Connect
```

**WebSocket Flow**: The endpoint at `/api/ws/{user_id}` [inference_online.py:54-83]() establishes a bidirectional connection. Two concurrent tasks run: `push_results_to_client` sends generated frames to the browser, while `handle_websocket_input` receives driving frames from the webcam. On disconnect or error, cleanup cancels tasks and removes the user from the connection manager.

Sources: [inference_online.py:54-83]()

### Input Handling

The `handle_websocket_input` function [inference_online.py:84-118]() processes two types of messages:

**Text Messages** (JSON):
```python
{
    "status": "pause"  # or "resume"
}
```

- `"pause"`: Sets `restart=True` flag via `conn_manager.update_data()` [inference_online.py:98-100]()
- `"resume"`: Sends `{"status": "send_frame"}` to client [inference_online.py:101-102]()

**Binary Messages** (Image Data):

When the client sends webcam frame bytes, the handler:
1. Converts bytes to tensor via `bytes_to_tensor()` [inference_online.py:109]()
2. Wraps tensor in `SimpleNamespace` params object [inference_online.py:110-111]()
3. Calls `pipeline.accept_new_params(params)` [inference_online.py:112]()

Sources: [inference_online.py:84-118]()

### Output Delivery

The `push_results_to_client` function [inference_online.py:120-170]() implements adaptive frame rate control:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MIN_FPS` | 10 | Minimum output frame rate |
| `MAX_FPS` | 30 | Maximum output frame rate |
| `SMOOTHING` | 0.8 | Exponential moving average factor |

**Adaptive FPS Algorithm**:

1. Monitor output queue size changes [inference_online.py:136-148]()
2. Calculate frame production rate: `raw_interval = elapsed / queue_size`
3. Apply EMA smoothing: `ema_frame_interval = 0.8 * old + 0.2 * new`
4. Clamp sleep time between `1/MAX_FPS` and `1/MIN_FPS` [inference_online.py:144]()
5. Adjust dynamically to match production rate without overflowing queues

The function continuously fetches frames from the user's output queue via `conn_manager.get_frame(user_id)` [inference_online.py:150]() and sends them as binary data over the WebSocket [inference_online.py:155]().

Sources: [inference_online.py:120-170]()

## Prediction Loop

```mermaid
graph LR
    subgraph Main["Main Thread"]
        WSHandler["WebSocket Handler"]
    end
    
    subgraph PredThread["Prediction Thread"]
        Loop["prediction_loop()"]
        Check["stop_event.is_set()?"]
        Produce["pipeline.produce_outputs()"]
        Convert["map(pil_to_frame, images)"]
        Queue["put_frames_to_output_queue()"]
    end
    
    subgraph Pipeline["Pipeline Process"]
        GenProc["generate_process"]
        Model["PersonaLive Model"]
    end
    
    WSHandler -->|"start_prediction_thread()"| Loop
    Loop --> Check
    Check -->|"False"| Produce
    Produce --> Convert
    Convert --> Queue
    Queue --> Check
    
    Check -->|"True"| End["Thread exits"]
    
    Produce --> GenProc
    GenProc --> Model
    Model -.->|"Generated frames"| Produce
    
    style Main fill:#f9f9f9
    style PredThread fill:#f5f5f5
    style Pipeline fill:#efefef
```

**Prediction Thread**: The `start_prediction_thread` function [inference_online.py:172-190]() spawns a background thread that continuously calls `pipeline.produce_outputs()` to retrieve generated frames. The thread runs until `stop_event` is set, converting PIL images to frame bytes via `pil_to_frame()` and pushing them to the user's output queue asynchronously.

Sources: [inference_online.py:172-190]()

The `prediction_loop` function [inference_online.py:175-186]() includes throttling: if `produce_outputs()` returns an empty list, it sleeps for `THROTTLE = 0.001` seconds [inference_online.py:29]() before retrying, preventing busy-waiting.

Sources: [inference_online.py:175-186](), [inference_online.py:29]()

## HTTP Endpoints

### GET /api/queue

Returns the current number of connected users [inference_online.py:192-195]():

```json
{
    "queue_size": 3
}
```

Uses `conn_manager.get_user_count()` to query active connections.

Sources: [inference_online.py:192-195]()

### GET /api/settings

Returns pipeline configuration and schema information [inference_online.py:197-212]():

```json
{
    "info": {...},              // Pipeline.Info.schema()
    "input_params": {...},      // Pipeline.InputParams.schema()
    "max_queue_size": 10,
    "page_content": "<html>..." // Markdown rendered to HTML
}
```

The endpoint retrieves schema definitions from the `Pipeline.Info` and `Pipeline.InputParams` classes, and renders `page_content` markdown to HTML using the `markdown2` library [inference_online.py:202]().

Sources: [inference_online.py:197-212]()

### POST /api/upload_reference_image

Accepts a reference portrait image upload [inference_online.py:214-223]():

1. Receives file via `UploadFile` parameter [inference_online.py:215]()
2. Reads bytes: `data = await ref_image.read()` [inference_online.py:217]()
3. Converts to PIL: `img = bytes_to_pil(data)` [inference_online.py:218]()
4. Fuses reference: `pipeline.fuse_reference(img)` [inference_online.py:219]()
5. Returns `{"status": "ok"}` on success [inference_online.py:220]()

This endpoint must be called before streaming begins, as it initializes the reference portrait that drives the animation.

Sources: [inference_online.py:214-223]()

### POST /api/reset

Resets the pipeline state [inference_online.py:225-231]():

```python
try:
    self.pipeline.reset()
except Exception as e:
    raise HTTPException(status_code=500, detail='Failed to reset pipeline')
```

Calls `pipeline.reset()` to clear internal state, including motion banks and history keyframes. This allows switching reference images or starting a fresh animation session.

Sources: [inference_online.py:225-231]()

## Static File Serving

The application serves the built Svelte frontend from `./webcam/frontend/public` [inference_online.py:233-238]():

```python
if not os.path.exists("./webcam/frontend/public"):
    os.makedirs("./webcam/frontend/public")

self.app.mount(
    "/", StaticFiles(directory="./webcam/frontend/public", html=True), name="public"
)
```

The directory is created if it doesn't exist, and FastAPI's `StaticFiles` middleware serves index.html and all assets at the root path. This requires the frontend to be built before running the server (see [Building and Deployment](#5.4)).

Sources: [inference_online.py:233-238]()

## Configuration

The web interface is configured through `webcam/config.py`, imported as `config` [inference_online.py:22](). Key configuration parameters include:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config.host` | `str` | Server bind address (default: "0.0.0.0") |
| `config.port` | `int` | Server port (default: 7860) |
| `config.max_queue_size` | `int` | Maximum frames per user queue |
| `config.acceleration` | `str` | "tensorrt", "xformers", or "none" |
| `config.reload` | `bool` | Auto-reload on code changes |
| `config.ssl_certfile` | `str` | Optional SSL certificate path |
| `config.ssl_keyfile` | `str` | Optional SSL key path |

The `acceleration` setting determines which pipeline implementation to import [inference_online.py:295-298]():

```python
if config.acceleration == "tensorrt":
    from webcam.vid2vid_trt import Pipeline
else:
    from webcam.vid2vid import Pipeline
```

Sources: [inference_online.py:22](), [inference_online.py:295-316]()

## Multiprocessing Configuration

The application uses `spawn` method for multiprocessing [inference_online.py:292]():

```python
mp.set_start_method("spawn", force=True)
```

This ensures child processes start with fresh Python interpreters, preventing CUDA context issues and enabling clean isolation between the main server process and the pipeline worker process.

Sources: [inference_online.py:292]()

## Graceful Shutdown

```mermaid
sequenceDiagram
    participant OS as "Operating System"
    participant Signal as "signal_handler"
    participant App as "App Instance"
    participant CleanupThread as "Cleanup Thread"
    participant ConnMgr as "ConnectionManager"
    participant Pipeline as "Pipeline"
    
    OS->>Signal: SIGINT or SIGTERM
    Signal->>CleanupThread: Start cleanup thread
    
    CleanupThread->>App: cleanup()
    App->>App: shutdown_event.set()
    App->>App: Stop produce_predictions_stop_event
    App->>App: Cancel produce_predictions_task
    
    App->>ConnMgr: disconnect_all(pipeline)
    ConnMgr->>ConnMgr: For each user
    ConnMgr->>Pipeline: Clean user resources
    
    App->>CleanupThread: Cleanup complete
    CleanupThread->>Signal: Join with timeout=5s
    Signal->>OS: sys.exit(0)
```

**Shutdown Sequence**: The application registers signal handlers for SIGINT (Ctrl+C) and SIGTERM [inference_online.py:290-291]() that trigger graceful cleanup:

1. Set `shutdown_event` to signal all components [inference_online.py:246]()
2. Stop prediction threads via `produce_predictions_stop_event` [inference_online.py:248-249]()
3. Cancel async prediction task [inference_online.py:251-256]()
4. Disconnect all users and clean pipeline resources [inference_online.py:258-261]()

The cleanup runs in a separate thread with a 5-second timeout [inference_online.py:280-283]() to prevent hanging during shutdown.

Sources: [inference_online.py:267-285](), [inference_online.py:244-263](), [inference_online.py:288-291]()

## Error Handling

The WebSocket endpoint implements comprehensive error handling [inference_online.py:68-82]():

| Exception | Handler | Action |
|-----------|---------|--------|
| `ServerFullException` | Log error | Reject connection when `max_queue_size` exceeded |
| `WebSocketDisconnect` | Log info | Normal disconnection, trigger cleanup |
| Generic `Exception` | Log error | Unexpected errors, trigger cleanup |
| `finally` block | Always execute | Cancel sender task, disconnect user, cleanup |

The input loop [inference_online.py:84-118]() and output loop [inference_online.py:120-170]() also include error handling to log issues and propagate exceptions to the outer handler.

Sources: [inference_online.py:68-82](), [inference_online.py:103-104](), [inference_online.py:116-118](), [inference_online.py:169-170]()

## MIME Type Configuration

The application explicitly registers JavaScript MIME type [inference_online.py:27]():

```python
mimetypes.add_type("application/javascript", ".js")
```

This ensures JavaScript files are served with the correct `Content-Type` header, preventing browser issues with strict MIME type checking.

Sources: [inference_online.py:27]()

## Entry Point

The main entry point [inference_online.py:288-329]() follows this sequence:

1. Register signal handlers for graceful shutdown
2. Set multiprocessing start method to `"spawn"`
3. Check CUDA device availability
4. Import appropriate `Pipeline` class based on acceleration setting
5. Initialize `Pipeline` with config and device
6. Create `App` instance with config and pipeline
7. Store global `app_instance` reference for signal handler
8. Run `uvicorn` server with SSL options if configured
9. Handle `KeyboardInterrupt` to trigger cleanup

The server runs indefinitely until receiving a termination signal or keyboard interrupt.

Sources: [inference_online.py:288-329]()

## Related Components

The web interface integrates with several other system components:

- **Pipeline Classes**: `vid2vid.py` or `vid2vid_trt.py` provide the core inference functionality (see [Video-to-Video Pipeline](#6.1))
- **PersonaLive Wrappers**: `wrapper.py` or `wrapper_trt.py` encapsulate model execution (see [PersonaLive Wrappers](#6.2))
- **Configuration System**: `webcam/config.py` loads settings from YAML (see [Configuration System](#7.1))
- **Utility Functions**: `webcam/util.py` provides image conversion helpers
- **Frontend**: Svelte application in `webcam/frontend/` (see [Frontend Architecture](#5.2))

Sources: [inference_online.py:22-24](), [inference_online.py:295-298]()

---

# Page: Backend Architecture

# Backend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_online.py

</details>



## Purpose and Scope

This document describes the FastAPI-based backend server architecture that powers PersonaLive's web interface. It covers the HTTP REST API endpoints, WebSocket streaming infrastructure, connection management system, and background processing threads. For information about the Svelte frontend components and their interaction with this backend, see [Frontend Architecture](#5.2). For details on the WebSocket protocol and frame transmission mechanisms, see [Real-time Communication](#5.3).

## Server Design Overview

The backend is implemented as a FastAPI application wrapped in an `App` class that manages the lifecycle of connections, background tasks, and the inference pipeline.

```mermaid
graph TB
    subgraph "Application Initialization"
        Main["main block<br/>(inference_online.py:288-329)"]
        Config["config: Args<br/>(webcam.config)"]
        Device["device: torch.device"]
    end
    
    subgraph "Pipeline Selection"
        TRTCheck{"acceleration == 'tensorrt'?"}
        VidPipeline["Pipeline<br/>(vid2vid.py)"]
        TRTPipeline["Pipeline<br/>(vid2vid_trt.py)"]
    end
    
    subgraph "App Class (inference_online.py:32-264)"
        AppInit["__init__"]
        FastAPIApp["self.app: FastAPI"]
        ConnMgr["self.conn_manager:<br/>ConnectionManager"]
        PredStop["self.produce_predictions_stop_event:<br/>threading.Event"]
        PredTask["self.produce_predictions_task:<br/>asyncio.Task"]
        InitApp["init_app()"]
    end
    
    subgraph "FastAPI Configuration"
        CORS["CORSMiddleware<br/>(allow all origins)"]
        WSRoute["WebSocket /api/ws/{user_id}"]
        HTTPRoutes["HTTP Endpoints"]
        StaticFiles["Static File Mount<br/>(./webcam/frontend/public)"]
    end
    
    Main --> Config
    Main --> Device
    Config --> TRTCheck
    TRTCheck -->|Yes| TRTPipeline
    TRTCheck -->|No| VidPipeline
    VidPipeline --> AppInit
    TRTPipeline --> AppInit
    Config --> AppInit
    
    AppInit --> FastAPIApp
    AppInit --> ConnMgr
    AppInit --> PredStop
    AppInit --> PredTask
    AppInit --> InitApp
    
    InitApp --> CORS
    InitApp --> WSRoute
    InitApp --> HTTPRoutes
    InitApp --> StaticFiles
```

**Server Initialization Flow**

The server bootstraps in the following sequence:

1. **Multiprocessing Setup**: Sets spawn method for multiprocessing at [inference_online.py:292]()
2. **Device Selection**: Determines CUDA availability at [inference_online.py:294]()
3. **Pipeline Selection**: Imports either standard or TensorRT pipeline based on `config.acceleration` at [inference_online.py:295-298]()
4. **App Instantiation**: Creates `App` instance with configuration and pipeline at [inference_online.py:302]()
5. **Uvicorn Server**: Launches the FastAPI application via uvicorn at [inference_online.py:309-316]()

**Sources**: [inference_online.py:288-329]()

## HTTP API Endpoints

The backend exposes four HTTP REST endpoints for configuration retrieval, state management, and reference image upload.

| Endpoint | Method | Purpose | Request Body | Response |
|----------|--------|---------|--------------|----------|
| `/api/queue` | GET | Query current user count | None | `{"queue_size": int}` |
| `/api/settings` | GET | Retrieve pipeline configuration schema | None | JSON schema + page content |
| `/api/upload_reference_image` | POST | Upload reference portrait image | `multipart/form-data` (image file) | `{"status": "ok"}` |
| `/api/reset` | POST | Reset pipeline state | None | Success/error status |

### Queue Status Endpoint

```mermaid
graph LR
    Client["HTTP Client"]
    Endpoint["GET /api/queue<br/>(inference_online.py:192-195)"]
    ConnMgr["ConnectionManager.<br/>get_user_count()"]
    Response["JSONResponse<br/>{queue_size: int}"]
    
    Client --> Endpoint
    Endpoint --> ConnMgr
    ConnMgr --> Response
    Response --> Client
```

The `/api/queue` endpoint returns the number of currently connected users. The frontend uses this to display server load status.

**Sources**: [inference_online.py:192-195]()

### Settings Schema Endpoint

The `/api/settings` endpoint exposes the pipeline's configuration schema using Pydantic models:

```mermaid
graph TB
    Client["HTTP Client"]
    Endpoint["GET /api/settings<br/>(inference_online.py:197-212)"]
    
    subgraph "Schema Extraction"
        InfoSchema["pipeline.Info.schema()"]
        InfoInstance["pipeline.Info()"]
        InputSchema["pipeline.InputParams.schema()"]
        PageContent["Markdown conversion<br/>(markdown2)"]
    end
    
    Response["JSONResponse<br/>{info, input_params,<br/>max_queue_size,<br/>page_content}"]
    
    Client --> Endpoint
    Endpoint --> InfoSchema
    Endpoint --> InfoInstance
    Endpoint --> InputSchema
    Endpoint --> PageContent
    InfoSchema --> Response
    InfoInstance --> Response
    InputSchema --> Response
    PageContent --> Response
    Response --> Client
```

The response includes:
- **info**: Schema for pipeline metadata
- **input_params**: Schema for configurable parameters
- **max_queue_size**: Maximum concurrent users allowed
- **page_content**: Rendered HTML from markdown documentation

**Sources**: [inference_online.py:197-212]()

### Reference Image Upload Endpoint

```mermaid
graph LR
    Client["HTTP Client<br/>(multipart/form-data)"]
    Endpoint["POST /api/upload_reference_image<br/>(inference_online.py:214-223)"]
    Read["await ref_image.read()"]
    Convert["bytes_to_pil(data)<br/>(webcam.util)"]
    Fuse["pipeline.fuse_reference(img)"]
    Response["{'status': 'ok'}"]
    
    Client -->|"UploadFile"| Endpoint
    Endpoint --> Read
    Read --> Convert
    Convert --> Fuse
    Fuse --> Response
    Response --> Client
```

This endpoint is **required** before streaming can begin. It:
1. Receives an uploaded image file via FastAPI's `UploadFile`
2. Converts raw bytes to PIL Image using `bytes_to_pil` helper
3. Calls `pipeline.fuse_reference()` to process and store the reference portrait
4. Returns success status

If processing fails, raises `HTTPException(status_code=500)`.

**Sources**: [inference_online.py:214-223](), [webcam/util.py]()

### Reset Endpoint

The `/api/reset` endpoint clears the pipeline's internal state, allowing users to start fresh without reconnecting:

```mermaid
graph LR
    Client["HTTP Client"]
    Endpoint["POST /api/reset<br/>(inference_online.py:225-231)"]
    Reset["pipeline.reset()"]
    Response["Success/Error"]
    
    Client --> Endpoint
    Endpoint --> Reset
    Reset --> Response
    Response --> Client
```

This calls the pipeline's `reset()` method, which clears motion history, keyframe banks, and other stateful components.

**Sources**: [inference_online.py:225-231]()

## WebSocket Architecture

The WebSocket endpoint handles bidirectional real-time communication for streaming animation frames. Each user connects with a unique UUID.

```mermaid
graph TB
    subgraph "WebSocket Lifecycle"
        Connect["Client connects to<br/>/api/ws/{user_id}<br/>(inference_online.py:54-83)"]
        Register["conn_manager.connect()<br/>Creates user queues"]
        
        subgraph "Concurrent Tasks"
            Sender["sender_task:<br/>push_results_to_client<br/>(inference_online.py:120-170)"]
            Receiver["handle_websocket_input<br/>(inference_online.py:84-118)"]
            PredThread["start_prediction_thread<br/>(inference_online.py:172-190)"]
        end
        
        Disconnect["Client disconnects<br/>(WebSocketDisconnect)"]
        Cleanup["Cleanup:<br/>- Cancel sender_task<br/>- conn_manager.disconnect()<br/>- Stop prediction event"]
    end
    
    Connect --> Register
    Register --> Sender
    Register --> Receiver
    Register --> PredThread
    
    Disconnect --> Cleanup
```

**Connection Lifecycle**

1. **Connection**: User connects with UUID at [inference_online.py:55-59]()
2. **Registration**: `ConnectionManager.connect()` creates input/output queues for the user
3. **Task Spawning**: Three concurrent operations begin:
   - **Sender Task**: Asynchronously sends generated frames to client
   - **Receiver Loop**: Handles incoming messages from client
   - **Prediction Thread**: Background thread generates frames continuously
4. **Disconnection**: On disconnect, cleanup cancels tasks and removes user queues at [inference_online.py:74-82]()

**Exception Handling**

The endpoint catches three exception types:
- `ServerFullException`: When `max_queue_size` is exceeded
- `WebSocketDisconnect`: Normal client disconnection
- Generic `Exception`: Unexpected errors

**Sources**: [inference_online.py:54-83]()

### WebSocket Input Handler

```mermaid
graph TB
    subgraph "handle_websocket_input (inference_online.py:84-118)"
        Loop["while True:<br/>await websocket.receive()"]
        
        subgraph "Message Type Dispatch"
            TextMsg["message['text']:<br/>JSON control messages"]
            BytesMsg["message['bytes']:<br/>Binary frame data"]
        end
        
        subgraph "Text Message Handling"
            Parse["json.loads(text_data)"]
            Status{"status field"}
            Pause["'pause':<br/>Update user params<br/>restart=True"]
            Resume["'resume':<br/>Send 'send_frame'<br/>JSON response"]
        end
        
        subgraph "Bytes Message Handling"
            Convert["bytes_to_tensor(image_data)<br/>(webcam.util)"]
            CreateParams["params = SimpleNamespace()<br/>params.image = tensor"]
            Accept["pipeline.accept_new_params()"]
        end
    end
    
    Loop --> TextMsg
    Loop --> BytesMsg
    
    TextMsg --> Parse
    Parse --> Status
    Status --> Pause
    Status --> Resume
    
    BytesMsg --> Convert
    Convert --> CreateParams
    CreateParams --> Accept
```

The input handler processes two message types:

**Text Messages** (JSON control signals):
- `{"status": "pause"}`: Signals the frontend to pause frame transmission by setting `restart=True` parameter
- `{"status": "resume"}`: Sends `{"status": "send_frame"}` back to client to resume transmission

**Binary Messages** (webcam frames):
- Converts raw bytes to PyTorch tensor via `bytes_to_tensor` at [inference_online.py:109]()
- Wraps tensor in `SimpleNamespace` parameter object
- Passes to `pipeline.accept_new_params()` for processing at [inference_online.py:112]()

**Sources**: [inference_online.py:84-118](), [webcam/util.py]()

### WebSocket Output Sender

```mermaid
graph TB
    subgraph "push_results_to_client (inference_online.py:120-170)"
        Init["Initialize FPS control:<br/>MIN_FPS=10, MAX_FPS=30<br/>SMOOTHING=0.8"]
        
        subgraph "Main Loop"
            GetQueueSize["await conn_manager.<br/>get_output_queue_size(user_id)"]
            
            subgraph "Dynamic FPS Adaptation"
                Burst{"Queue size<br/>increased?"}
                CalcInterval["raw_interval = elapsed / queue_size"]
                EMA["ema_frame_interval =<br/>SMOOTHING * old + (1-SMOOTHING) * raw"]
                Clamp["sleep_time = clamp(<br/>ema_frame_interval,<br/>1/MAX_FPS, 1/MIN_FPS)"]
            end
            
            GetFrame["frame = await<br/>conn_manager.get_frame(user_id)"]
            CheckFrame{"frame is None?"}
            Sleep1["await asyncio.sleep(0.001)"]
            SendBytes["await websocket.send_bytes(frame)"]
            Sleep2["await asyncio.sleep(sleep_time)"]
        end
    end
    
    Init --> GetQueueSize
    GetQueueSize --> Burst
    Burst -->|Yes| CalcInterval
    CalcInterval --> EMA
    EMA --> Clamp
    Burst -->|No| GetFrame
    Clamp --> GetFrame
    
    GetFrame --> CheckFrame
    CheckFrame -->|Yes| Sleep1
    CheckFrame -->|No| SendBytes
    Sleep1 --> GetQueueSize
    SendBytes --> Sleep2
    Sleep2 --> GetQueueSize
```

The sender task implements **adaptive FPS control** to match the pipeline's generation rate:

1. **Queue Size Monitoring**: Checks output queue size to detect frame bursts
2. **Interval Calculation**: When queue grows, calculates time elapsed per new frame
3. **EMA Smoothing**: Applies exponential moving average with α=0.8 to smooth jitter
4. **FPS Clamping**: Constrains frame rate between 10-30 FPS at [inference_online.py:144]()

This prevents frame accumulation in the queue while maintaining smooth playback.

**Sources**: [inference_online.py:120-170]()

## Connection Management

The `ConnectionManager` class (from `webcam.connection_manager`) maintains per-user state and queues. While the implementation is in a separate file, its interface is central to the backend architecture:

```mermaid
graph TB
    subgraph "ConnectionManager Interface"
        Connect["connect(user_id, websocket,<br/>max_queue_size)"]
        Disconnect["disconnect(user_id, pipeline)"]
        DisconnectAll["disconnect_all(pipeline)"]
        
        subgraph "Per-User State"
            CheckUser["check_user(user_id)"]
            UpdateData["update_data(user_id, params)"]
            SendJSON["send_json(user_id, data)"]
        end
        
        subgraph "Queue Operations"
            GetFrame["get_frame(user_id)"]
            PutFrames["put_frames_to_output_queue<br/>(user_id, frames)"]
            GetQueueSize["get_output_queue_size(user_id)"]
        end
        
        GetUserCount["get_user_count()"]
    end
    
    Connect -.-> CheckUser
    Connect -.-> UpdateData
    Disconnect -.-> GetFrame
    
    UpdateData -.-> SendJSON
    GetFrame -.-> GetQueueSize
    PutFrames -.-> GetQueueSize
```

**Key Responsibilities**:
- Maintains per-user `input_queue` and `output_queue` (asyncio queues)
- Enforces `max_queue_size` limit on concurrent connections
- Tracks WebSocket connections for each user
- Provides async methods for queue operations
- Handles graceful cleanup on user disconnect

**Sources**: [inference_online.py:37](), [webcam/connection_manager.py]()

## Background Processing

Frame generation runs in a separate thread to avoid blocking the async event loop. This design prevents inference operations from interfering with WebSocket I/O.

```mermaid
graph TB
    subgraph "start_prediction_thread (inference_online.py:172-190)"
        Create["Create threading.Event:<br/>produce_predictions_stop_event"]
        
        subgraph "prediction_loop (inference_online.py:175-186)"
            Check{"stop_event.is_set()?"}
            Produce["images = pipeline.<br/>produce_outputs()"]
            EmptyCheck{"len(images) == 0?"}
            Sleep["time.sleep(THROTTLE)<br/>THROTTLE=0.001"]
            Convert["frames = list(map(<br/>pil_to_frame, images))"]
            Enqueue["asyncio.run_coroutine_threadsafe(<br/>conn_manager.put_frames_to_output_queue,<br/>event_loop)"]
        end
        
        WrapThread["asyncio.create_task(<br/>asyncio.to_thread(prediction_loop))"]
    end
    
    Create --> WrapThread
    WrapThread --> Check
    Check -->|No| Produce
    Check -->|Yes| End["Thread exits"]
    Produce --> EmptyCheck
    EmptyCheck -->|Yes| Sleep
    EmptyCheck -->|No| Convert
    Sleep --> Check
    Convert --> Enqueue
    Enqueue --> Check
```

**Thread Architecture**

1. **Event Creation**: Creates `threading.Event` for graceful shutdown at [inference_online.py:173]()
2. **Loop Function**: Defines `prediction_loop` that continuously calls `pipeline.produce_outputs()` at [inference_online.py:175-186]()
3. **Thread Wrapping**: Uses `asyncio.to_thread()` to run blocking function in executor at [inference_online.py:188-190]()
4. **Cross-thread Communication**: Uses `asyncio.run_coroutine_threadsafe()` to safely enqueue frames from thread to async context at [inference_online.py:183-186]()

**Throttling**: If no frames are produced, sleeps for 1ms (`THROTTLE=0.001`) to avoid busy-waiting at [inference_online.py:29]().

**Sources**: [inference_online.py:172-190](), [inference_online.py:29]()

## Cleanup and Shutdown

The backend implements graceful shutdown handling to ensure proper resource cleanup:

```mermaid
graph TB
    subgraph "Shutdown Triggers"
        SIGINT["SIGINT (Ctrl+C)"]
        SIGTERM["SIGTERM"]
        KeyboardInt["KeyboardInterrupt"]
        FastAPIShutdown["FastAPI shutdown event"]
    end
    
    subgraph "signal_handler (inference_online.py:267-285)"
        Handler["signal_handler(signum, frame)"]
        CheckApp{"app_instance<br/>exists?"}
        CreateThread["threading.Thread(<br/>target=trigger_cleanup)"]
        RunCleanup["loop.run_until_complete(<br/>app_instance.cleanup())"]
        Join["thread.join(timeout=5)"]
        Exit["sys.exit(0)"]
    end
    
    subgraph "App.cleanup (inference_online.py:244-263)"
        SetShutdown["shutdown_event.set()"]
        StopPred["produce_predictions_stop_event.set()"]
        CancelTask["produce_predictions_task.cancel()"]
        AwaitTask["await produce_predictions_task"]
        DisconnectAll["await conn_manager.disconnect_all(pipeline)"]
    end
    
    SIGINT --> Handler
    SIGTERM --> Handler
    Handler --> CheckApp
    CheckApp -->|Yes| CreateThread
    CreateThread --> RunCleanup
    RunCleanup --> SetShutdown
    SetShutdown --> StopPred
    StopPred --> CancelTask
    CancelTask --> AwaitTask
    AwaitTask --> DisconnectAll
    DisconnectAll --> Join
    Join --> Exit
    
    FastAPIShutdown --> SetShutdown
    KeyboardInt --> SetShutdown
```

**Shutdown Sequence**

1. **Signal Registration**: Registers handlers for `SIGINT` and `SIGTERM` at [inference_online.py:290-291]()
2. **Signal Handler**: Creates cleanup thread to avoid blocking signal context at [inference_online.py:267-285]()
3. **Cleanup Method**: `App.cleanup()` executes ordered shutdown at [inference_online.py:244-263]():
   - Sets shutdown event flag
   - Stops prediction thread via `produce_predictions_stop_event`
   - Cancels prediction task and awaits cancellation
   - Disconnects all users via `conn_manager.disconnect_all()`
4. **Thread Join**: Waits up to 5 seconds for cleanup completion at [inference_online.py:283]()

**Multiple Entry Points**: Cleanup can be triggered by:
- Unix signals (`SIGINT`, `SIGTERM`)
- Keyboard interrupt in main loop at [inference_online.py:318-326]()
- FastAPI shutdown event at [inference_online.py:240-242]()

**Sources**: [inference_online.py:244-285](), [inference_online.py:290-291](), [inference_online.py:240-242]()

## CORS and Static Files

The backend serves both API endpoints and the compiled frontend:

```mermaid
graph LR
    subgraph "Middleware Configuration (inference_online.py:46-52)"
        CORS["CORSMiddleware:<br/>allow_origins=['*']<br/>allow_credentials=True<br/>allow_methods=['*']<br/>allow_headers=['*']"]
    end
    
    subgraph "Static File Serving (inference_online.py:233-238)"
        Check["os.path.exists(<br/>'./webcam/frontend/public')"]
        Create["os.makedirs() if needed"]
        Mount["app.mount('/',<br/>StaticFiles(directory=<br/>'./webcam/frontend/public',<br/>html=True))"]
    end
    
    CORS -.-> |"Configured on"| FastAPI["FastAPI app"]
    Mount -.-> |"Mounted on"| FastAPI
```

**CORS Configuration**: Allows all origins (`*`) to enable local development and cross-origin WebSocket connections at [inference_online.py:46-52]().

**Static Serving**: Mounts the compiled Svelte frontend from `./webcam/frontend/public` as root path at [inference_online.py:236-238](). Creates directory if missing at [inference_online.py:233-234]().

**Sources**: [inference_online.py:46-52](), [inference_online.py:233-238]()

## Summary

The backend architecture implements a multi-layered design:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **App Class** | FastAPI application wrapper and lifecycle manager | [inference_online.py:32-264]() |
| **HTTP Endpoints** | REST API for configuration and state management | [inference_online.py:192-231]() |
| **WebSocket Endpoint** | Real-time bidirectional frame streaming | [inference_online.py:54-83]() |
| **Connection Manager** | Per-user queue and state management | [webcam/connection_manager.py]() |
| **Prediction Thread** | Background frame generation in separate thread | [inference_online.py:172-190]() |
| **Dynamic FPS** | Adaptive frame rate control via EMA smoothing | [inference_online.py:120-170]() |
| **Graceful Shutdown** | Signal handling and resource cleanup | [inference_online.py:244-285]() |

This architecture enables concurrent multi-user support with isolated processing pipelines, adaptive performance tuning, and robust error handling. The clear separation between HTTP endpoints (configuration), WebSocket (streaming), and background threads (inference) allows each component to operate independently while maintaining coordinated state management through the `ConnectionManager`.

**Sources**: [inference_online.py:1-329]()

---

# Page: Frontend Architecture

# Frontend Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webcam/frontend/src/lib/components/ImageInput.svelte
- webcam/frontend/src/lib/components/VideoInput.svelte
- webcam/frontend/src/routes/+page.svelte

</details>



This page documents the Svelte-based frontend architecture for PersonaLive's web interface. It covers the component hierarchy, state management through Svelte stores, frame capture pipeline, and integration points with the backend API. For backend server implementation, see [Backend Architecture](#5.1). For WebSocket protocol details, see [Real-time Communication](#5.3).

## Technology Stack

The frontend is built using **SvelteKit** with TypeScript, utilizing the following core technologies:

| Technology | Purpose | Location |
|------------|---------|----------|
| SvelteKit | Frontend framework and routing | `webcam/frontend/` |
| TypeScript | Type-safe development | `*.ts`, `*.svelte` files |
| Tailwind CSS | Styling framework | Component `class` attributes |
| rvfc-polyfill | Video frame callback API | `VideoInput.svelte` |
| Canvas API | Image processing and cropping | `ImageInput.svelte`, `VideoInput.svelte` |

**Sources:** [webcam/frontend/src/routes/+page.svelte:1-320](), [webcam/frontend/src/lib/components/VideoInput.svelte:1-124](), [webcam/frontend/src/lib/components/ImageInput.svelte:1-132]()

## Application Structure

### Component Hierarchy

```mermaid
graph TB
    subgraph "SvelteKit Application"
        Page["+page.svelte<br/>Main Controller"]
    end
    
    subgraph "Input Components"
        ImageInput["ImageInput.svelte<br/>Reference Portrait Upload"]
        VideoInput["VideoInput.svelte<br/>Webcam Frame Capture"]
        PipelineOpts["PipelineOptions.svelte<br/>Configuration UI"]
    end
    
    subgraph "Output Components"
        ImagePlayer["ImagePlayer.svelte<br/>Result Display"]
    end
    
    subgraph "Utility Components"
        Button["Button.svelte<br/>Action Buttons"]
        Warning["Warning.svelte<br/>Error Messages"]
        Logging["Logging.svelte<br/>Status Messages"]
        Spinner["Spinner.svelte<br/>Loading Indicator"]
        MediaSwitcher["MediaListSwitcher.svelte<br/>Camera Selection"]
    end
    
    subgraph "State Management"
        lcmLiveStatus["lcmLiveStatus<br/>Connection State"]
        referenceImageStore["referenceImageStore<br/>Reference Image Blob"]
        onFrameChangeStore["onFrameChangeStore<br/>Webcam Frame Blob"]
        referenceImageSent["referenceImageSent<br/>Upload Status Flag"]
    end
    
    subgraph "Frame Processing"
        FramePusher["FramePusher<br/>Throttled Frame Sender"]
    end
    
    Page --> ImageInput
    Page --> VideoInput
    Page --> ImagePlayer
    Page --> PipelineOpts
    Page --> Button
    Page --> Warning
    Page --> Logging
    Page --> Spinner
    
    VideoInput --> MediaSwitcher
    
    Page --> FramePusher
    Page --> lcmLiveStatus
    Page --> referenceImageStore
    Page --> onFrameChangeStore
    Page --> referenceImageSent
    
    ImageInput --> referenceImageStore
    ImageInput --> referenceImageSent
    VideoInput --> onFrameChangeStore
    FramePusher --> onFrameChangeStore
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:1-320]()

### Main Page Controller

The `+page.svelte` component serves as the root controller coordinating all UI elements and backend communication. Key responsibilities:

| Responsibility | Implementation | Lines |
|----------------|----------------|-------|
| Settings fetching | `getSettings()` async function | [54-63]() |
| Reference upload | `sendReference()` with FormData POST | [130-153]() |
| Session control | `toggleLcmLive()` start/stop logic | [162-203]() |
| State reset | `reset()` API call + UI cleanup | [106-128]() |
| Queue monitoring | `getQueueSize()` polling loop | [70-77]() |
| Preset selection | `selectPreset()` image loading | [87-103]() |

**Sources:** [webcam/frontend/src/routes/+page.svelte:54-203]()

## State Management

### Svelte Stores

PersonaLive uses Svelte's reactive stores for cross-component state sharing:

```mermaid
graph LR
    subgraph "Store Definitions (lib/mediaStream.ts)"
        refStore["referenceImageStore<br/>writable<ImageBlob>"]
        refSent["referenceImageSent<br/>writable<boolean>"]
        frameStore["onFrameChangeStore<br/>writable<ImageBlob>"]
        streamStatus["mediaStreamStatus<br/>writable<enum>"]
        mediaStreamStore["mediaStream<br/>writable<MediaStream>"]
    end
    
    subgraph "Producers"
        ImageInput["ImageInput.svelte"]
        VideoInput["VideoInput.svelte"]
    end
    
    subgraph "Consumers"
        PageController["+page.svelte"]
        FramePusher["FramePusher"]
    end
    
    ImageInput -->|"referenceImageStore.set()"| refStore
    ImageInput -->|"referenceImageSent.set(false)"| refSent
    
    VideoInput -->|"onFrameChangeStore.set()"| frameStore
    
    PageController -->|"$referenceImageStore"| refStore
    PageController -->|"$referenceImageSent"| refSent
    PageController -->|"$onFrameChangeStore"| frameStore
    
    FramePusher -->|"$onFrameChangeStore"| frameStore
```

**Store Update Pattern:**

- **Write:** `storeName.set(value)` - Updates store state
- **Read:** `$storeName` - Reactive access in components
- **Subscribe:** `storeName.subscribe(callback)` - Programmatic access

**Sources:** [webcam/frontend/src/routes/+page.svelte:14](), [webcam/frontend/src/lib/components/ImageInput.svelte:3](), [webcam/frontend/src/lib/components/VideoInput.svelte:8-9]()

### Key State Variables

| Store | Type | Purpose | Updated By |
|-------|------|---------|------------|
| `referenceImageStore` | `{blob: Blob}` | Cropped reference portrait | `ImageInput.svelte` |
| `referenceImageSent` | `boolean` | Upload completion flag | `+page.svelte` |
| `onFrameChangeStore` | `{blob: Blob}` | Current webcam frame | `VideoInput.svelte` |
| `lcmLiveStatus` | `LCMLiveStatus enum` | WebSocket connection state | `lcmLive.ts` actions |
| `mediaStream` | `MediaStream` | Active video stream | `mediaStream.ts` actions |

**Sources:** [webcam/frontend/src/routes/+page.svelte:14]()

## Image Input Component

### Component Architecture

The `ImageInput.svelte` component handles reference portrait selection, automatic cropping, and store updates.

```mermaid
graph TB
    subgraph "ImageInput.svelte Component"
        FileInput["<input type='file'><br/>Hidden file selector"]
        PreviewImg["<img> Element<br/>Display uploaded image"]
        Canvas["<canvas> Element<br/>Hidden processing buffer"]
    end
    
    subgraph "Public Methods"
        LoadBlob["loadBlob(blob)<br/>Load from preset/external"]
        Clear["clear()<br/>Reset component state"]
    end
    
    subgraph "Internal Functions"
        OnSelect["onSelect(e)<br/>File input handler"]
        Process["process()<br/>Crop to square + convert"]
    end
    
    subgraph "Processing Pipeline"
        CropLogic["Center crop to square<br/>Math.min(w, h)"]
        CanvasDraw["ctx.drawImage()<br/>Resize to 512x512"]
        BlobConvert["canvas.toBlob()<br/>JPEG quality=1"]
    end
    
    FileInput -->|"on:change"| OnSelect
    OnSelect --> LoadBlob
    LoadBlob --> PreviewImg
    PreviewImg -->|"on:load"| Process
    
    Process --> CropLogic
    CropLogic --> CanvasDraw
    CanvasDraw --> BlobConvert
    BlobConvert --> StoreUpdate["referenceImageStore.set()"]
    
    Clear --> StoreUpdate
    Clear --> PreviewImg
    Clear --> Canvas
```

**Sources:** [webcam/frontend/src/lib/components/ImageInput.svelte:1-132]()

### Cropping Algorithm

The component applies center-crop logic to ensure square aspect ratio:

```typescript
// Implemented in process() function
const w = imgEl.naturalWidth;
const h = imgEl.naturalHeight;
const side = Math.min(w, h);      // Use smaller dimension
const x = (w - side) / 2;         // Center horizontally
const y = (h - side) / 2;         // Center vertically

ctx.drawImage(imgEl, x, y, side, side, 0, 0, width, height);
```

**Image Processing Flow:**

1. User selects file or preset → `onSelect()` / `loadBlob()` triggered
2. Create object URL → `previewUrl = URL.createObjectURL(blob)`
3. Image loads → `<img on:load={process}>` fires
4. Extract square crop → Canvas `drawImage()` with calculated bounds
5. Convert to JPEG blob → `canvas.toBlob(..., "image/jpeg", 1)`
6. Update store → `referenceImageStore.set({blob})`
7. Reset upload flag → `referenceImageSent.set(false)`

**Sources:** [webcam/frontend/src/lib/components/ImageInput.svelte:60-79]()

### Public API

| Method | Parameters | Purpose | Called By |
|--------|------------|---------|-----------|
| `clear()` | None | Reset state, revoke URLs, clear canvas | `+page.svelte` reset handler |
| `loadBlob(blob)` | `Blob` | Load image from external source | `+page.svelte` preset selector |

**Sources:** [webcam/frontend/src/lib/components/ImageInput.svelte:20-41](), [43-50]()

## Video Input Component

### Frame Capture Pipeline

The `VideoInput.svelte` component captures webcam frames at high frequency and processes them for transmission.

```mermaid
graph TB
    subgraph "Video Element"
        Video["<video> Element<br/>Displays mediaStream"]
        MediaStream["mediaStream Store<br/>getUserMedia() result"]
    end
    
    subgraph "Frame Callback Loop"
        RequestFrame["requestVideoFrameCallback()<br/>Browser API"]
        OnFrameChange["onFrameChange(now, metadata)<br/>Callback handler"]
        ThrottleCheck["now - lastMillis < THROTTLE<br/>Limit to 120 FPS"]
    end
    
    subgraph "Frame Processing"
        CropCalc["Calculate center square<br/>min(width, height)"]
        FlipTransform["ctx.scale(-1, 1)<br/>Horizontal mirror"]
        CanvasDraw["ctx.drawImage()<br/>Draw + resize to 512x512"]
        BlobConvert["canvas.toBlob()<br/>JPEG conversion"]
    end
    
    subgraph "Output"
        StoreUpdate["onFrameChangeStore.set()"]
    end
    
    MediaStream --> Video
    Video --> RequestFrame
    RequestFrame --> OnFrameChange
    OnFrameChange --> ThrottleCheck
    
    ThrottleCheck -->|"Pass"| CropCalc
    ThrottleCheck -->|"Skip"| RequestFrame
    
    CropCalc --> FlipTransform
    FlipTransform --> CanvasDraw
    CanvasDraw --> BlobConvert
    BlobConvert --> StoreUpdate
    StoreUpdate --> RequestFrame
```

**Sources:** [webcam/frontend/src/lib/components/VideoInput.svelte:43-78]()

### Throttling Mechanism

Frame capture is throttled to maximum 120 FPS to balance responsiveness and performance:

```typescript
const THROTTLE = 1000 / 120;  // ~8.33ms between frames
let lastMillis = 0;

async function onFrameChange(now: DOMHighResTimeStamp, ...) {
  if (now - lastMillis < THROTTLE) {
    videoFrameCallbackId = videoEl.requestVideoFrameCallback(onFrameChange);
    return;
  }
  // ... process frame
  lastMillis = now;  // Update for next iteration
}
```

**Actual transmission rate** is further controlled by `FramePusher` (typically 1-30 FPS).

**Sources:** [webcam/frontend/src/lib/components/VideoInput.svelte:22-23](), [43-47]()

### Mirror Transform

The component applies horizontal flip for natural mirror-like display:

```typescript
ctx.save();
ctx.scale(-1, 1);              // Flip horizontally
ctx.translate(-size.width, 0);  // Reposition after flip
ctx.drawImage(videoEl, x0, y0, width0, height0, 0, 0, size.width, size.height);
ctx.restore();
```

This ensures users see themselves as they would in a mirror, improving UX during recording.

**Sources:** [webcam/frontend/src/lib/components/VideoInput.svelte:62-66]()

## Frame Transmission System

### FramePusher Class

The `FramePusher` manages throttled frame transmission to the backend, allowing dynamic FPS adjustment:

```mermaid
graph TB
    subgraph "FramePusher Instance"
        Constructor["new FramePusher(sendFunc)<br/>Initialize with callback"]
        Timer["setInterval timer<br/>FPS-based delay"]
        SendFunction["sendFunc callback<br/>Provided by lcmLiveActions"]
    end
    
    subgraph "Public Methods"
        Start["start()<br/>Begin transmission loop"]
        Stop["stop()<br/>Clear interval"]
        SetFPS["setFPS(fps)<br/>Update transmission rate"]
    end
    
    subgraph "Transmission Loop"
        Interval["setInterval<br/>1000/fps ms"]
        ReadStore["$onFrameChangeStore<br/>Read current frame"]
        SendFrame["sendFunc(blob)<br/>Transmit via WebSocket"]
    end
    
    Constructor --> SendFunction
    Start --> Timer
    Timer --> Interval
    Interval --> ReadStore
    ReadStore --> SendFrame
    SendFrame --> SendFunction
    
    SetFPS --> Stop
    SetFPS --> Start
    
    Stop --> Timer
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:30-31]()

### FPS Control Integration

The main page exposes FPS control via slider, dynamically updating transmission rate:

```svelte
<input 
  type="range" 
  min="1" 
  max="30" 
  step="1" 
  bind:value={fps} 
/>
```

```typescript
let fps: number = 15;
const framePusher = new FramePusher(lcmLiveActions.send);
$: framePusher.setFPS(fps);  // Reactive statement updates FPS
```

**Rate calculation:** Interval = `1000 / fps` milliseconds between frames.

**Sources:** [webcam/frontend/src/routes/+page.svelte:29-31](), [278-287]()

## User Workflow Implementation

### Three-Step Activation Flow

PersonaLive's UI enforces a three-step workflow to ensure proper initialization:

```mermaid
graph LR
    Step1["① Upload/Select<br/>Reference Portrait"]
    Step2["② Fuse<br/>Send to Backend"]
    Step3["③ Start/Stop<br/>Begin Streaming"]
    
    Step1 -->|"referenceImageStore updated"| Step2
    Step2 -->|"POST /api/upload_reference_image"| Backend[("Backend<br/>Reference Fusion")]
    Backend -->|"referenceImageSent = true"| Step3
    Step3 -->|"WebSocket + FramePusher"| Streaming["Real-time<br/>Generation"]
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:86-103](), [130-153](), [162-203]()

### State Guards

Each step validates prerequisites:

| Step | Guard Condition | Error Message | Code Location |
|------|-----------------|---------------|---------------|
| ② Fuse | `$referenceImageStore?.blob.size > 0` | "Please select reference portrait first." | [132-135]() |
| ③ Start | `$referenceImageSent === true` | "Please fuse reference portrait first." | [164-168]() |
| Reset | `isLCMRunning === false` | Button disabled | [299]() |

**Sources:** [webcam/frontend/src/routes/+page.svelte:132-135](), [164-168](), [299]()

### Button State Management

```typescript
// ② Fuse button
<Button 
  on:click={sendReference} 
  disabled={$referenceImageSent}  // Disable after successful upload
>

// ③ Start/Stop button
<Button 
  on:click={toggleLcmLive} 
  disabled={disabled}  // Disable during state transitions
>
  {#if isLCMRunning}
    ③ Stop
  {:else}
    ③ Start
  {/if}
</Button>

// Reset button
<Button 
  on:click={reset} 
  disabled={isLCMRunning || disable_reset}  // Require stopped state
>
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:289-299]()

## Preset System

### Preset Gallery

The UI provides seven preset portraits for quick testing:

```typescript
const presetImages = [
  '/presets/1.jpeg', 
  '/presets/2.jpeg',
  '/presets/3.jpeg',
  '/presets/4.jpeg',
  '/presets/5.jpeg',
  '/presets/6.jpeg',
  '/presets/7.jpeg',
];
```

**Selection Flow:**

1. User clicks preset thumbnail
2. `selectPreset(imageUrl)` fetches image as blob
3. Blob passed to `imageInputComponent.loadBlob(blob)`
4. `ImageInput` processes and updates store
5. Visual feedback shows selected state

**Sources:** [webcam/frontend/src/routes/+page.svelte:34-42](), [87-103]()

### Grid Layout

Presets rendered in responsive grid:

```svelte
<div class="grid grid-cols-7 sm:grid-cols-7 gap-1">
  {#each presetImages as imgUrl}
    <button 
      on:click={() => selectPreset(imgUrl)}
      class="{selectedPreset === imgUrl ? 'border-blue-500 ring-2' : 'border-transparent'}"
    >
      <img src={imgUrl} alt="Preset" />
      {#if selectedPreset === imgUrl}
        <svg><!-- checkmark icon --></svg>
      {/if}
    </button>
  {/each}
</div>
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:233-253]()

## HTTP API Integration

### Endpoint Communication

The frontend communicates with backend via HTTP for configuration and state management:

```mermaid
graph LR
    subgraph "Frontend Requests"
        GetSettings["GET /api/settings<br/>Fetch UI config"]
        GetQueue["GET /api/queue<br/>Poll queue status"]
        PostRef["POST /api/upload_reference_image<br/>Upload reference blob"]
        PostReset["POST /api/reset<br/>Clear backend state"]
    end
    
    subgraph "Backend Responses"
        Settings["pipelineParams<br/>pipelineInfo<br/>maxQueueSize"]
        QueueData["current queue size"]
        UploadStatus["200 OK / Error"]
        ResetStatus["200 OK / Error"]
    end
    
    GetSettings --> Settings
    GetQueue --> QueueData
    PostRef --> UploadStatus
    PostReset --> ResetStatus
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:54-77](), [114-128](), [130-153]()

### Settings Loading

On component mount, fetch backend configuration:

```typescript
async function getSettings() {
  const settings = await fetch(`/api/settings`).then((r) => r.json());
  pipelineParams = settings.input_params.properties;
  pipelineInfo = settings.info.properties;
  isImageMode = pipelineInfo.input_mode.default === PipelineMode.IMAGE;
  maxQueueSize = settings.max_queue_size;
  pageContent = settings.page_content;
  toggleQueueChecker(true);
}
```

**Retrieved data used for:**
- Dynamic UI rendering (width, height parameters)
- Mode detection (image vs video input)
- Queue monitoring configuration

**Sources:** [webcam/frontend/src/routes/+page.svelte:54-63]()

### Reference Upload

FormData POST with multipart encoding:

```typescript
async function sendReference() {
  const refBlob = $referenceImageStore?.blob;
  
  const form = new FormData();
  form.append("ref_image", refBlob, "reference.jpg");

  const res = await fetch(`/api/upload_reference_image`, {
    method: "POST",
    body: form
  });

  if (res.ok) {
    referenceImageSent.set(true);
  }
}
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:130-153]()

## Component Lifecycle

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Browser
    participant Page as +page.svelte
    participant Backend as FastAPI Server
    participant ImageInput
    participant VideoInput
    
    Browser->>Page: Load page
    Page->>Page: onMount()
    Page->>Backend: GET /api/settings
    Backend-->>Page: Configuration data
    Page->>Page: Initialize UI state
    Page->>ImageInput: Render with width/height
    ImageInput->>ImageInput: Setup canvas context
    Page->>VideoInput: Render (if image mode)
    VideoInput->>VideoInput: Setup canvas context
    Page->>Page: Start queue checker
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:46-63]()

### Streaming Session Lifecycle

```mermaid
sequenceDiagram
    participant User
    participant Page as +page.svelte
    participant FramePusher
    participant WebSocket
    participant Backend
    
    User->>Page: Click "③ Start"
    Page->>Page: Validate referenceImageSent
    Page->>FramePusher: start()
    Page->>WebSocket: Connect via lcmLiveActions
    WebSocket-->>Backend: Establish connection
    
    loop Every 1000/fps ms
        FramePusher->>FramePusher: Read onFrameChangeStore
        FramePusher->>WebSocket: Send frame blob
        WebSocket->>Backend: Transmit frame
    end
    
    User->>Page: Click "③ Stop"
    Page->>FramePusher: stop()
    Page->>WebSocket: Pause connection
```

**Sources:** [webcam/frontend/src/routes/+page.svelte:162-203]()

### Cleanup on Destroy

```typescript
onDestroy(() => {
  framePusher.stop();  // Stop transmission loop
});
```

Prevents memory leaks and dangling intervals when component unmounts.

**Sources:** [webcam/frontend/src/routes/+page.svelte:50-52]()

## UI Layout Structure

### Responsive Grid

Main content uses two-column responsive grid:

```svelte
<article class="grid grid-cols-1 sm:grid-cols-[325px_1fr] gap-8">
  <div class="flex flex-col gap-2">
    <!-- Left column: Inputs -->
    <ImageInput />
    {#if isImageMode}
      <VideoInput />
    {/if}
  </div>
  
  <div class="flex flex-col gap-2">
    <!-- Right column: Output -->
    <ImagePlayer />
    <div class="flex gap-4 justify-center">
      <!-- Control buttons -->
    </div>
  </div>
</article>
```

**Breakpoints:**
- Mobile (`< 640px`): Single column stacked layout
- Desktop (`≥ 640px`): Fixed 325px left column, fluid right column

**Sources:** [webcam/frontend/src/routes/+page.svelte:230-303]()

## Component Communication Summary

| Source | Mechanism | Target | Data Type |
|--------|-----------|--------|-----------|
| `ImageInput` | Store write | `referenceImageStore` | `{blob: Blob}` |
| `VideoInput` | Store write | `onFrameChangeStore` | `{blob: Blob}` |
| `+page.svelte` | Store read | `$referenceImageStore` | Reactive binding |
| `FramePusher` | Store read | `$onFrameChangeStore` | Polling in interval |
| `+page.svelte` | HTTP POST | `/api/upload_reference_image` | FormData |
| `+page.svelte` | Method call | `ImageInput.loadBlob()` | Direct function call |
| `+page.svelte` | Method call | `ImageInput.clear()` | Direct function call |

**Sources:** [webcam/frontend/src/routes/+page.svelte:1-320](), [webcam/frontend/src/lib/components/ImageInput.svelte:1-132](), [webcam/frontend/src/lib/components/VideoInput.svelte:1-124]()

---

# Page: Real-time Communication

# Real-time Communication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_online.py
- webcam/frontend/src/routes/+page.svelte

</details>



## Purpose and Scope

This document explains PersonaLive's real-time communication system, which enables low-latency streaming of generated portrait animations from server to browser. The system uses WebSocket protocol for bidirectional communication, implementing adaptive frame rate control, efficient frame pushing mechanisms, and multi-user queue management.

**Key Topics Covered:**
- WebSocket protocol and message types (JSON control, binary frames)
- Connection lifecycle from establishment to cleanup
- Frame pushing mechanism with queue-based buffering
- Dynamic FPS control based on queue occupancy
- Multi-user session management and capacity limits

For information about the broader FastAPI backend architecture, see page 5.1. For details on the frontend components that consume this stream, see page 5.2.

---

## Overview

PersonaLive's real-time communication system is built on WebSocket connections managed by the `ConnectionManager` class ([webcam/connection_manager.py]()). The architecture separates concerns into three layers:

1. **WebSocket Protocol Layer:** Handles raw WebSocket connections, message framing, and connection state
2. **Session Management Layer:** Maintains per-user state with isolated asyncio queues for control and frame data
3. **Frame Delivery Layer:** Implements adaptive frame rate control and queue-based buffering

Each connected user receives a dedicated WebSocket endpoint at `/api/ws/{user_id}` ([inference_online.py:54]()) with two asyncio queues:
- **Input Queue:** Receives control commands and parameter updates from client
- **Output Queue:** Buffers generated video frames for delivery to client

The system supports multiple concurrent users sharing GPU resources, with configurable capacity limits and automatic queue overflow handling.

**Sources:** [webcam/connection_manager.py:1-176](), [inference_online.py:54-83]()

---

## System Integration

The following diagram shows how the ConnectionManager fits into the broader web infrastructure:

```mermaid
graph TB
    subgraph "FastAPI Application"
        WSEndpoint["/api/ws/{user_id}<br/>WebSocket Endpoint"]
        APIEndpoints["Other Endpoints<br/>/api/queue<br/>/api/upload_reference_image"]
    end
    
    subgraph "ConnectionManager"
        ConnMgr["ConnectionManager<br/>instance"]
        ActiveConns["active_connections<br/>Dict[UUID, session]"]
    end
    
    subgraph "Per-User Session Data"
        WS["WebSocket<br/>connection"]
        InputQ["queue<br/>asyncio.Queue<br/>params"]
        OutputQ["output_queue<br/>asyncio.Queue<br/>frames"]
    end
    
    subgraph "Async Tasks"
        InputHandler["handle_websocket_input()<br/>receives messages"]
        OutputSender["push_results_to_client()<br/>sends frames"]
    end
    
    subgraph "Prediction Thread"
        PredLoop["prediction_loop()<br/>threading.Thread"]
        Pipeline["Pipeline.produce_outputs()"]
    end
    
    WSEndpoint --> ConnMgr
    ConnMgr --> ActiveConns
    ActiveConns --> WS
    ActiveConns --> InputQ
    ActiveConns --> OutputQ
    
    WSEndpoint --> InputHandler
    WSEndpoint --> OutputSender
    
    InputHandler --> WS
    InputHandler --> InputQ
    
    PredLoop --> Pipeline
    Pipeline --> ConnMgr
    ConnMgr --> OutputQ
    
    OutputQ --> OutputSender
    OutputSender --> WS
    
    APIEndpoints --> ConnMgr
```

**Sources:** [inference_online.py:39-90](), [webcam/connection_manager.py:19-21]()

---

## Data Structures

### Active Connections Storage

The ConnectionManager maintains a dictionary mapping user UUIDs to session data:

```python
active_connections: Dict[UUID, Dict[str, Union[WebSocket, asyncio.Queue]]]
```

Each user session contains three components:

| Key | Type | Purpose |
|-----|------|---------|
| `"websocket"` | `WebSocket` | The FastAPI WebSocket connection object |
| `"queue"` | `asyncio.Queue` | Input queue for parameter updates and control commands |
| `"output_queue"` | `asyncio.Queue` | Output queue for video frames to be sent to client |

**Sources:** [webcam/connection_manager.py:10-21](), [webcam/connection_manager.py:35-39]()

---

## Connection Lifecycle

The following state diagram illustrates the complete lifecycle of a user connection:

```mermaid
stateDiagram-v2
    [*] --> Connecting: WebSocket request
    
    Connecting --> CheckingCapacity: websocket.accept()
    
    CheckingCapacity --> Rejected: user_count >= max_queue_size
    CheckingCapacity --> Connected: capacity available
    
    Rejected --> [*]: ServerFullException
    
    Connected --> Active: Create queues<br/>Send connected/wait/send_frame
    
    Active --> Active: receive messages<br/>send frames<br/>update queues
    
    Active --> Disconnecting: WebSocketDisconnect<br/>or error
    
    Disconnecting --> CleaningUp: cancel sender_task<br/>conn_manager.disconnect()
    
    CleaningUp --> ClosingWebSocket: get_websocket()<br/>websocket.close()
    
    ClosingWebSocket --> DeletingUser: delete_user()
    
    DeletingUser --> [*]: clear queues<br/>remove from active_connections
```

### Connection Establishment

The `connect()` method handles the initial connection handshake:

1. **Accept WebSocket:** Calls `await websocket.accept()` ([webcam/connection_manager.py:26]())
2. **Check Capacity:** Verifies user count against `max_queue_size` ([webcam/connection_manager.py:27-33]())
3. **Create Session:** Initializes dictionary with websocket and two queues ([webcam/connection_manager.py:35-39]())
4. **Send Status Messages:** Sends JSON messages for connection status, wait, and frame request ([webcam/connection_manager.py:40-44]())

If the server is at capacity, a `ServerFullException` is raised ([webcam/connection_manager.py:13-16]()).

### Active Session Management

During an active session, the ConnectionManager provides several state query methods:

- `check_user(user_id)`: Returns boolean indicating if user session exists ([webcam/connection_manager.py:46-47]())
- `get_user_count()`: Returns total number of active connections ([webcam/connection_manager.py:86-87]())
- `get_websocket(user_id)`: Returns websocket if connected, None otherwise ([webcam/connection_manager.py:89-95]())

The `get_websocket()` method performs state validation by checking `websocket.client_state == WebSocketState.CONNECTED` ([webcam/connection_manager.py:93]()).

### Disconnection and Cleanup

The `disconnect()` method performs a three-phase cleanup ([webcam/connection_manager.py:97-111]()):

1. **Close WebSocket:** Attempts to close the websocket connection gracefully
2. **Delete User Data:** Calls `delete_user()` to remove session from active connections
3. **Clear Queues:** The `delete_user()` method drains both queues using `get_nowait()` in a loop ([webcam/connection_manager.py:69-84]())

For application shutdown, `disconnect_all()` iterates through all users and closes the pipeline ([webcam/connection_manager.py:113-125]()).

**Sources:** [webcam/connection_manager.py:23-44](), [webcam/connection_manager.py:97-125](), [inference_online.py:62-89]()

---

## Frame Pushing Mechanism

### Queue-Based Frame Delivery

The frame pushing system uses two asyncio queues per user to decouple frame production from delivery:

```mermaid
graph TB
    subgraph "Client Side"
        FramePusher["FramePusher<br/>frontend/framePusher"]
        ImagePlayer["ImagePlayer.svelte"]
    end
    
    subgraph "WebSocket Layer"
        WS["WebSocket Connection<br/>/api/ws/{user_id}"]
    end
    
    subgraph "Server Side Queues"
        InputQ["InputQueue<br/>asyncio.Queue<br/>SimpleNamespace params"]
        OutputQ["OutputQueue<br/>asyncio.Queue<br/>bytes (JPEG frames)"]
    end
    
    subgraph "Processing"
        Pipeline["prediction_loop()<br/>Thread"]
        Producer["pipeline.produce_outputs()"]
        Pusher["push_results_to_client()<br/>async task"]
    end
    
    FramePusher -->|"Binary JPEG"| WS
    WS -->|"receive_bytes()"| InputQ
    
    Pipeline --> Producer
    Producer -->|"pil_to_frame()"| OutputQ
    OutputQ --> Pusher
    Pusher -->|"send_bytes()"| WS
    WS -->|"Binary JPEG"| ImagePlayer
```

### Output Queue Overflow Handling

The `put_frames_to_output_queue()` method ([webcam/connection_manager.py:151-161]()) implements a **drop-oldest strategy** to maintain real-time responsiveness:

```
For each frame in batch:
  If queue is full:
    Drop oldest frame (get_nowait)
  Add new frame (put)
```

This ensures:
- **No memory growth:** Queue size remains bounded by `max_queue_size`
- **Recent frame priority:** Latest frames always delivered, older frames discarded under load
- **Continuous operation:** No blocking when client is slow

The queue size is monitored by `get_output_queue_size()` ([webcam/connection_manager.py:170-175]()) for adaptive FPS control.

### Input Queue Clear-and-Put Pattern

The `update_data()` method ([webcam/connection_manager.py:49-58]()) uses a clear-and-put pattern for parameter updates:

```
Clear all existing items in queue
Put new parameter object
```

This prevents stale control messages from accumulating, ensuring the pipeline always processes the most recent user command.

**Sources:** [webcam/connection_manager.py:49-68](), [webcam/connection_manager.py:151-175](), [inference_online.py:175-186]()

---

## WebSocket Protocol

### Message Types and Format

PersonaLive uses a hybrid WebSocket protocol with two distinct message types:

| Message Type | Direction | Data Format | Content | Usage |
|--------------|-----------|-------------|---------|--------|
| JSON Text | Bidirectional | `{"status": "...", ...}` | Control commands, status updates | Connection handshake, pause/resume |
| Binary | Server→Client | Raw bytes (JPEG) | Generated video frames | Frame streaming |
| Binary | Client→Server | Raw bytes (JPEG) | Webcam captures | Driving video input |

### Protocol Flow Diagram

```mermaid
sequenceDiagram
    participant Client as "Browser Client"
    participant WS as "WebSocket /api/ws/{user_id}"
    participant Handler as "handle_websocket_input()"
    participant Pusher as "push_results_to_client()"
    participant Pipeline as "prediction_loop()"
    
    Client->>WS: Connect
    WS->>Client: {"status": "connected"}
    WS->>Client: {"status": "wait"}
    WS->>Client: {"status": "send_frame"}
    
    Note over Client,Pipeline: Active Streaming Phase
    
    loop Frame Capture
        Client->>Handler: Binary (webcam frame)
        Handler->>Pipeline: bytes_to_tensor() → InputQueue
    end
    
    loop Frame Generation
        Pipeline->>Pusher: JPEG frames → OutputQueue
        Pusher->>Client: Binary (generated frame)
    end
    
    Client->>Handler: {"status": "pause"}
    Handler->>Pipeline: restart=True → InputQueue
    
    Client->>Handler: {"status": "resume"}
    Handler->>Client: {"status": "send_frame"}
    
    Client->>WS: Disconnect
    WS->>Handler: WebSocketDisconnect
    WS->>Pusher: Cancel task
```

### Connection Handshake

Upon connection establishment, the server sends three JSON status messages ([inference_online.py:40-44]()):

1. **`{"status": "connected", "message": "Connected"}`** - Acknowledges connection
2. **`{"status": "wait"}`** - Indicates server is ready
3. **`{"status": "send_frame"}`** - Signals client to begin sending webcam frames

### Control Messages

The `handle_websocket_input()` function ([inference_online.py:84-118]()) processes two types of control messages:

| Client Message | Server Action | Purpose |
|----------------|---------------|---------|
| `{"status": "pause"}` | Update InputQueue with `restart=True` | Pause streaming, signal pipeline restart |
| `{"status": "resume"}` | Respond with `{"status": "send_frame"}` | Resume streaming session |

### Frame Streaming Protocol

**Client to Server (Driving Frames):**
- Binary WebSocket messages containing JPEG-encoded webcam captures
- Processed by `bytes_to_tensor()` ([inference_online.py:109]()) and passed to pipeline via `accept_new_params()`

**Server to Client (Generated Frames):**
- Binary WebSocket messages containing JPEG-encoded generated frames
- Sent via `websocket.send_bytes(frame)` ([inference_online.py:155]())
- Consumed by frontend `ImagePlayer` component (see page 5.2)

**Sources:** [inference_online.py:54-118](), [inference_online.py:120-170](), [webcam/connection_manager.py:127-149]()

## Dynamic FPS Control

### Adaptive Frame Rate Algorithm

The `push_results_to_client()` function ([inference_online.py:120-170]()) implements an adaptive frame rate control algorithm that dynamically adjusts delivery speed based on queue occupancy. This prevents both frame accumulation (causing latency) and starvation (causing stuttering).

**Algorithm Components:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MIN_FPS` | 10 | Minimum delivery rate to maintain smoothness |
| `MAX_FPS` | 30 | Maximum delivery rate to prevent overwhelming client |
| `SMOOTHING` | 0.8 | EMA smoothing factor for frame interval |

### Frame Interval Calculation

The algorithm monitors queue size changes to estimate frame generation rate ([inference_online.py:136-148]()):

```
1. Detect queue burst: queue_size > last_queue_size
2. Calculate elapsed time since last burst
3. Compute raw interval: elapsed / queue_size
4. Apply EMA smoothing: 
   ema_interval = SMOOTHING * old_interval + (1 - SMOOTHING) * raw_interval
5. Clamp sleep time: min(max(ema_interval, 1/MAX_FPS), 1/MIN_FPS)
```

**Adaptive FPS Control Flow:**

```mermaid
graph TB
    Start["push_results_to_client()"]
    CheckQueue["get_output_queue_size()"]
    Compare{"queue_size ><br/>last_queue_size?"}
    CalcInterval["raw_interval =<br/>elapsed / queue_size"]
    ApplyEMA["ema_frame_interval =<br/>SMOOTHING * old +<br/>(1-SMOOTHING) * raw"]
    ClampSleep["sleep_time =<br/>min(max(ema, 1/30), 1/10)"]
    GetFrame["get_frame(user_id)"]
    SendFrame["websocket.send_bytes()"]
    Sleep["asyncio.sleep(sleep_time)"]
    
    Start --> CheckQueue
    CheckQueue --> Compare
    Compare -->|"Yes (burst detected)"| CalcInterval
    Compare -->|"No"| GetFrame
    CalcInterval --> ApplyEMA
    ApplyEMA --> ClampSleep
    ClampSleep --> GetFrame
    GetFrame --> SendFrame
    SendFrame --> Sleep
    Sleep --> CheckQueue
```

### Behavior Under Different Load Conditions

**High Generation Rate (queue filling):**
- Algorithm detects bursts more frequently
- Decreases `sleep_time` (increases delivery FPS)
- Prevents queue overflow by delivering frames faster

**Low Generation Rate (queue draining):**
- Longer time between bursts
- Increases `sleep_time` (decreases delivery FPS)
- Reduces CPU usage on client side

**Steady State:**
- EMA smoothing prevents jitter from temporary fluctuations
- Delivery rate matches generation rate with minimal latency

**Sources:** [inference_online.py:120-170]()

---

## Multi-User Management

### Session Isolation Architecture

Each connected user receives isolated resources managed by the `ConnectionManager`:

```mermaid
graph TB
    subgraph "ConnectionManager"
        ActiveConns["active_connections<br/>Dict[UUID, session]"]
    end
    
    subgraph "User A Session"
        WSA["WebSocket A"]
        InputQA["InputQueue A"]
        OutputQA["OutputQueue A"]
    end
    
    subgraph "User B Session"
        WSB["WebSocket B"]
        InputQB["InputQueue B"]
        OutputQB["OutputQueue B"]
    end
    
    subgraph "Shared Resources"
        Pipeline["Pipeline<br/>(Single GPU)"]
        PredLoop["prediction_loop()<br/>(Thread)"]
    end
    
    ActiveConns --> WSA
    ActiveConns --> InputQA
    ActiveConns --> OutputQA
    ActiveConns --> WSB
    ActiveConns --> InputQB
    ActiveConns --> OutputQB
    
    PredLoop --> Pipeline
    Pipeline -->|"Batch frames"| OutputQA
    Pipeline -->|"Batch frames"| OutputQB
```

### Capacity Control

The `connect()` method enforces server capacity limits ([webcam/connection_manager.py:27-33]()):

```
If get_user_count() >= max_queue_size:
  Send {"status": "error", "message": "Server is full"}
  Close websocket
  Raise ServerFullException
```

The `/api/queue` endpoint ([inference_online.py:192-195]()) allows clients to check current server load before attempting connection.

### Session Data Structure

Each user session is stored as a dictionary in `active_connections` ([webcam/connection_manager.py:35-39]()):

```python
{
    "websocket": WebSocket,
    "queue": asyncio.Queue,        # Input queue for params
    "output_queue": asyncio.Queue  # Output queue for frames
}
```

**Sources:** [webcam/connection_manager.py:10-47](), [webcam/connection_manager.py:86-95](), [inference_online.py:192-195]()

---

## Cross-Thread Communication

### Thread Architecture

Real-time communication bridges two execution contexts with different threading models:

```mermaid
graph TB
    subgraph "Main Thread - AsyncIO Event Loop"
        WSEndpoint["WebSocket Endpoint<br/>@app.websocket()"]
        HandleInput["handle_websocket_input()<br/>async task"]
        PushResults["push_results_to_client()<br/>async task"]
        ConnMgr["ConnectionManager"]
        OutputQ["output_queue<br/>asyncio.Queue"]
    end
    
    subgraph "Background Thread - Synchronous"
        PredLoop["prediction_loop()<br/>while not stop_event"]
        Pipeline["pipeline.produce_outputs()"]
        MapFrames["map(pil_to_frame, images)"]
        RunCoroutine["asyncio.run_coroutine_threadsafe()"]
    end
    
    WSEndpoint --> HandleInput
    WSEndpoint --> PushResults
    HandleInput --> ConnMgr
    
    PredLoop --> Pipeline
    Pipeline -->|"List[PIL.Image]"| MapFrames
    MapFrames -->|"List[bytes]"| RunCoroutine
    RunCoroutine -->|"Schedule in event loop"| ConnMgr
    ConnMgr -->|"put_frames_to_output_queue()"| OutputQ
    OutputQ --> PushResults
    PushResults --> WSEndpoint
```

### Thread-Safe Queue Operations

The prediction loop runs in a separate thread created by `start_prediction_thread()` ([inference_online.py:172-190]()). To safely communicate with the asyncio event loop, it uses `asyncio.run_coroutine_threadsafe()` ([inference_online.py:183-186]()):

```python
# In synchronous prediction thread
frames = list(map(pil_to_frame, images))
asyncio.run_coroutine_threadsafe(
    self.conn_manager.put_frames_to_output_queue(uid, frames),
    loop  # Reference to main event loop
)
```

This mechanism:
1. **Schedules** the async coroutine in the main event loop
2. **Executes** it in the asyncio context, not the prediction thread
3. **Ensures** thread-safe access to `asyncio.Queue` objects

### Thread Safety Properties

**Safe Operations:**
- `asyncio.Queue.put()` / `get()` - Called only from event loop via `run_coroutine_threadsafe()`
- `active_connections` dictionary - Modified only in event loop tasks

**Synchronization Points:**
- `threading.Event` - `produce_predictions_stop_event` for clean shutdown ([inference_online.py:173]())
- `asyncio.Event` - `shutdown_event` for application cleanup ([inference_online.py:41]())

**Sources:** [inference_online.py:172-190](), [inference_online.py:39-41]()

---

## Error Handling and Resilience

### Exception Types

The ConnectionManager defines and handles several exception scenarios:

| Exception | Source | Handling |
|-----------|--------|----------|
| `ServerFullException` | `connect()` when at capacity | Caught in websocket endpoint, logs error ([inference_online.py:75-76]()) |
| `WebSocketDisconnect` | WebSocket closes unexpectedly | Triggers cleanup in finally block ([inference_online.py:77-78]()) |
| Generic `Exception` | Any WebSocket operation | Logged and triggers cleanup ([inference_online.py:79-80]()) |

### Graceful Degradation

All WebSocket communication methods include error handling ([webcam/connection_manager.py:127-149]()):

```python
async def send_json(self, user_id: UUID, data: Dict):
    try:
        websocket = self.get_websocket(user_id)
        if websocket:
            await websocket.send_json(data)
    except Exception as e:
        logging.error(f"Error: Send json: {e}")
```

This pattern prevents exceptions in individual user operations from affecting other users.

### State Validation

The `get_websocket()` method validates connection state before returning the websocket ([webcam/connection_manager.py:89-95]()):

```python
def get_websocket(self, user_id: UUID) -> WebSocket:
    user_session = self.active_connections.get(user_id)
    if user_session:
        websocket = user_session["websocket"]
        if websocket.client_state == WebSocketState.CONNECTED:
            return user_session["websocket"]
    return None
```

This ensures that operations only proceed on valid, connected websockets.

**Sources:** [webcam/connection_manager.py:89-149](), [inference_online.py:75-90]()

---

## Summary

The `ConnectionManager` class provides a robust abstraction for managing multiple concurrent WebSocket connections in PersonaLive's real-time streaming system. Its queue-based architecture enables efficient frame delivery with automatic overflow handling, while its session management ensures proper resource cleanup. The class integrates seamlessly with FastAPI's async ecosystem and bridges between the asyncio event loop and the synchronous prediction thread through careful use of `asyncio.run_coroutine_threadsafe()`.

**Key Design Patterns:**
- **Session Isolation:** Each user has independent queues and websocket
- **Queue-Based Communication:** Decouples frame production from delivery
- **Graceful Degradation:** Errors in one user don't affect others
- **Capacity Control:** Prevents server overload via max_queue_size
- **Drop-Oldest Strategy:** Maintains real-time responsiveness under load

**Sources:** [webcam/connection_manager.py:1-176](), [inference_online.py:39-262]()

---

# Page: Building and Deployment

# Building and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- web_start.sh
- webcam/frontend/static/presets/1.jpeg
- webcam/frontend/static/presets/2.jpeg

</details>



This page covers the build and deployment process for the PersonaLive web interface. It explains how to prepare the Svelte frontend for production, start the FastAPI backend server, and deploy the complete web application for real-time portrait animation streaming.

For information about the backend architecture and API endpoints, see [Backend Architecture](#5.1). For details about the frontend component structure, see [Frontend Architecture](#5.2). For the communication protocol between client and server, see [Real-time Communication](#5.3).

---

## Overview

The PersonaLive web interface consists of two separate components that must be built and deployed independently:

1. **Frontend**: Svelte application that requires compilation from TypeScript/Svelte source to optimized JavaScript bundles
2. **Backend**: FastAPI server that serves the compiled frontend and provides WebSocket/HTTP APIs

The build process is streamlined through the `web_start.sh` script, which automates frontend compilation. The backend server (`inference_online.py`) serves both the compiled static assets and the inference API.

---

## Prerequisites

### Node.js Installation

The frontend requires Node.js 18 or later for building. The recommended installation method uses `nvm` (Node Version Manager):

```bash
# Install nvm
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash

# Install Node.js 18
nvm install 18
nvm use 18
```

### Python Environment

Ensure the PersonaLive conda environment is activated with base dependencies installed:

```bash
conda activate personalive
pip install -r requirements_base.txt
```

For TensorRT acceleration, also install the TensorRT dependencies (see [Acceleration and Optimization](#4.3)):

```bash
pip install -r requirements_trt.txt
python torch2trt.py
```

**Sources:** [README.md:116-123]()

---

## Frontend Build Process

### Build Script Overview

The `web_start.sh` script automates the complete frontend build workflow:

```mermaid
graph TB
    Start["web_start.sh execution"]
    CD1["cd webcam/"]
    CD2["cd frontend/"]
    Install["npm install"]
    Build["npm run build"]
    Check{"Build success?"}
    Success["Print success message"]
    Fail["Print error and exit"]
    Return["cd ../.."]
    
    Start --> CD1
    CD1 --> CD2
    CD2 --> Install
    Install --> Build
    Build --> Check
    Check -->|exit code 0| Success
    Check -->|non-zero| Fail
    Success --> Return
    
    style Start fill:#f9f9f9
    style Success fill:#f9f9f9
    style Fail fill:#f9f9f9
```

**Diagram: Frontend Build Workflow**

The script performs the following operations:
1. Navigates to `webcam/frontend/` directory
2. Installs npm dependencies via `npm install`
3. Compiles Svelte application via `npm run build`
4. Validates build success and reports status
5. Returns to repository root

**Sources:** [web_start.sh:1-11]()

### Build Artifacts

The build process generates optimized static assets in the `webcam/frontend/build/` directory:

| Artifact Type | Description | Purpose |
|--------------|-------------|---------|
| HTML files | Compiled page templates | Server-side rendering structure |
| JavaScript bundles | Minified application code | Client-side application logic |
| CSS files | Optimized stylesheets | Visual presentation |
| Source maps | Debug mappings | Development troubleshooting |

These artifacts are served by the FastAPI backend at runtime.

### Running the Build

Execute the build script from the repository root:

```bash
source web_start.sh
```

Expected output on success:
```
frontend build success
```

The build typically completes in 10-30 seconds depending on system performance.

**Sources:** [web_start.sh:1-11](), [README.md:116-123]()

---

## Backend Server Startup

### Inference Server Configuration

The backend server is started via `inference_online.py` with acceleration options:

```bash
python inference_online.py --acceleration [none|xformers|tensorrt]
```

### Acceleration Modes

| Mode | Use Case | Requirements | Performance |
|------|----------|--------------|-------------|
| `none` | RTX 50-series (Blackwell) | Base dependencies | Baseline |
| `xformers` | Memory-efficient attention | Base dependencies | ~1.5x faster |
| `tensorrt` | Maximum performance | TensorRT conversion | ~2x faster |

**RTX 50-Series Compatibility Note:** xformers is not fully compatible with Blackwell architecture. Use `--acceleration none` for these GPUs.

### Server Startup Sequence

```mermaid
graph TB
    Start["python inference_online.py"]
    ParseArgs["Parse command-line arguments"]
    LoadConfig["Load personalive_online.yaml"]
    InitWrapper["Initialize PersonaLive wrapper"]
    InitPipeline["Initialize Pipeline class"]
    StartFastAPI["Start FastAPI server"]
    MountStatic["Mount static files from frontend/build"]
    ListenWS["Listen for WebSocket connections"]
    ListenHTTP["Listen for HTTP requests"]
    Ready["Server ready at http://0.0.0.0:7860"]
    
    Start --> ParseArgs
    ParseArgs --> LoadConfig
    LoadConfig --> InitWrapper
    InitWrapper --> InitPipeline
    InitPipeline --> StartFastAPI
    StartFastAPI --> MountStatic
    MountStatic --> ListenWS
    MountStatic --> ListenHTTP
    ListenWS --> Ready
    ListenHTTP --> Ready
    
    style Start fill:#f9f9f9
    style Ready fill:#f9f9f9
```

**Diagram: Backend Server Initialization**

The server initialization process:
1. Parses acceleration mode from command-line arguments
2. Loads configuration from `configs/personalive_online.yaml`
3. Initializes PersonaLive model wrapper (PyTorch or TensorRT)
4. Creates `Pipeline` instance for multiprocessing
5. Starts FastAPI application with Uvicorn
6. Mounts compiled frontend from `webcam/frontend/build/`
7. Registers WebSocket and HTTP endpoints
8. Begins listening on port 7860

**Sources:** [README.md:149-159]()

---

## Complete Deployment Workflow

The following diagram shows the end-to-end deployment process with file system operations:

```mermaid
graph TB
    subgraph "Preparation Phase"
        CloneRepo["Clone repository<br/>git clone"]
        SetupEnv["Setup conda environment<br/>conda create -n personalive"]
        InstallDeps["Install Python dependencies<br/>pip install -r requirements_base.txt"]
        DownloadWeights["Download model weights<br/>python tools/download_weights.py"]
    end
    
    subgraph "Optional: TensorRT Acceleration"
        InstallTRT["Install TensorRT deps<br/>pip install -r requirements_trt.txt"]
        ConvertTRT["Convert models<br/>python torch2trt.py"]
        TRTEngines["Generate .engine files<br/>pretrained_weights/tensorrt/"]
    end
    
    subgraph "Frontend Build"
        BuildScript["Execute web_start.sh"]
        NPMInstall["npm install in webcam/frontend/"]
        NPMBuild["npm run build"]
        BuildArtifacts["Generate webcam/frontend/build/"]
    end
    
    subgraph "Backend Startup"
        StartServer["python inference_online.py"]
        LoadModels["Load PersonaLive models"]
        InitPipeline["Initialize multiprocessing pipeline"]
        MountStatic["Mount frontend build artifacts"]
        ServerReady["Server listening on :7860"]
    end
    
    subgraph "Client Access"
        Browser["Open http://0.0.0.0:7860"]
        ServeUI["Serve static HTML/JS/CSS"]
        WebSocketConn["Establish WebSocket connection"]
        StreamActive["Real-time animation streaming"]
    end
    
    CloneRepo --> SetupEnv
    SetupEnv --> InstallDeps
    InstallDeps --> DownloadWeights
    
    DownloadWeights --> InstallTRT
    InstallTRT --> ConvertTRT
    ConvertTRT --> TRTEngines
    
    DownloadWeights --> BuildScript
    TRTEngines -.Optional.-> StartServer
    
    BuildScript --> NPMInstall
    NPMInstall --> NPMBuild
    NPMBuild --> BuildArtifacts
    
    BuildArtifacts --> StartServer
    StartServer --> LoadModels
    LoadModels --> InitPipeline
    InitPipeline --> MountStatic
    MountStatic --> ServerReady
    
    ServerReady --> Browser
    Browser --> ServeUI
    ServeUI --> WebSocketConn
    WebSocketConn --> StreamActive
    
    style CloneRepo fill:#f9f9f9
    style StreamActive fill:#f9f9f9
```

**Diagram: Complete Deployment Pipeline from Clone to Streaming**

This workflow shows dependencies between phases. The TensorRT acceleration path is optional but recommended for production deployments requiring maximum throughput.

**Sources:** [README.md:40-159]()

---

## Configuration and Ports

### Default Server Configuration

The FastAPI server uses the following default configuration:

| Parameter | Value | Configuration |
|-----------|-------|---------------|
| Host | `0.0.0.0` | Bind to all interfaces |
| Port | `7860` | Primary web interface port |
| CORS | Enabled | Cross-origin requests allowed |
| WebSocket | Enabled | Real-time streaming protocol |

### Accessing the Interface

After server startup, access the web interface at:
- Primary: `http://0.0.0.0:7860`
- Alternative: `http://localhost:7860` (if primary fails)
- Network: `http://<server-ip>:7860` (for remote access)

The server automatically serves the compiled frontend and handles routing for both static assets and API endpoints.

**Sources:** [README.md:153-159]()

### Port Modification

To change the server port, modify the Uvicorn configuration in the backend startup code. The server must be restarted after configuration changes.

---

## Production Deployment Considerations

### Resource Requirements

| Resource | Minimum | Recommended | Notes |
|----------|---------|-------------|-------|
| GPU VRAM | 12GB | 24GB+ | Supports multiple concurrent users |
| CPU Cores | 4 | 8+ | For multiprocessing pipeline |
| RAM | 16GB | 32GB+ | Model loading and queues |
| Storage | 20GB | 50GB+ | Model weights and caching |

### Multi-User Deployment

The `ConnectionManager` in the backend supports multiple concurrent users through per-user queue isolation. For high-concurrency deployments:

1. **GPU Allocation**: Each user's frames are processed sequentially through shared GPU resources
2. **Process Isolation**: The `generate_process` daemon prevents blocking between users
3. **Queue Management**: Independent input/output queues per user prevent interference
4. **Session Management**: WebSocket connections tracked by unique `user_id`

For details on the multi-user architecture, see [Real-time Communication](#5.3).

### Firewall Configuration

Ensure the following ports are accessible:

```bash
# Allow HTTP/WebSocket traffic on port 7860
ufw allow 7860/tcp
```

### HTTPS/SSL Deployment

For production deployments with SSL, use a reverse proxy (nginx, Apache) in front of the FastAPI server:

```nginx
# Example nginx configuration
server {
    listen 443 ssl;
    server_name your-domain.com;
    
    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;
    
    location / {
        proxy_pass http://localhost:7860;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

The WebSocket upgrade headers are required for real-time communication to function correctly.

---

## Troubleshooting Build Issues

### Frontend Build Failures

**Issue: npm install fails with dependency conflicts**

Solution:
```bash
cd webcam/frontend
rm -rf node_modules package-lock.json
npm install
```

**Issue: npm run build fails with TypeScript errors**

Verify Node.js version:
```bash
node --version  # Should be 18.x or later
npm --version   # Should be 9.x or later
```

**Issue: Build output not found by FastAPI server**

Verify build artifacts exist:
```bash
ls -la webcam/frontend/build/
```

The directory should contain `index.html` and asset directories.

**Sources:** [web_start.sh:1-11]()

### Backend Startup Failures

**Issue: ModuleNotFoundError for acceleration libraries**

For xformers:
```bash
pip install xformers
```

For TensorRT:
```bash
pip install -r requirements_trt.txt
python torch2trt.py  # Must rebuild engines
```

**Issue: Port 7860 already in use**

Check for existing processes:
```bash
lsof -i :7860
kill <PID>  # Kill the existing process
```

**Issue: CUDA out of memory during server startup**

Reduce batch size or use streaming mode. See configuration parameters in [Parameter Reference](#7.2).

### Model Loading Issues

**Issue: Model weights not found**

Verify weight structure matches expected layout:
```bash
ls -R pretrained_weights/
```

Re-run download script if necessary:
```bash
python tools/download_weights.py
```

**Issue: TensorRT engine incompatible with current GPU**

Rebuild engines for your specific hardware:
```bash
python torch2trt.py
```

TensorRT engines are hardware-specific and must be rebuilt when deploying to different GPU architectures.

**Sources:** [README.md:126-148]()

---

## Summary

The build and deployment process follows a three-phase pattern:

1. **Preparation**: Install dependencies, download weights, optionally convert to TensorRT
2. **Build**: Execute `web_start.sh` to compile Svelte frontend into static assets
3. **Deploy**: Start `inference_online.py` with appropriate acceleration mode

The system is designed for single-command deployment after initial setup, with the build artifacts cached for subsequent server restarts. Production deployments should consider reverse proxy configuration for SSL, firewall rules for port access, and hardware resources for multi-user concurrency.

**Sources:** [README.md:40-159](), [web_start.sh:1-11]()

---

# Page: Pipeline Implementation

# Pipeline Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webcam/vid2vid.py

</details>



## Purpose and Scope

This document describes the pipeline integration layer that wraps PersonaLive for real-time processing in the web interface. Specifically, it covers the `vid2vid.py` and `vid2vid_trt.py` modules that expose PersonaLive through a standardized `Pipeline` interface, manage multiprocessing for concurrent inference, and handle queue-based communication between the web server and model worker.

For information about the FastAPI server and WebSocket handling, see [Backend Architecture](#6.1). For details on the frontend implementation, see [Frontend Setup](#6.3).

## Overview

The pipeline integration layer serves as an adapter between the web server's request-response cycle and PersonaLive's video generation capabilities. It implements a multiprocessing architecture where:

- **Main Process**: Handles web requests, manages queues, and coordinates the worker process
- **Worker Process**: Runs PersonaLive model inference in isolation to avoid GIL bottlenecks
- **Queue Communication**: Three queues facilitate bidirectional data flow between processes

Two implementations exist with identical interfaces but different backend models:
- `vid2vid.py`: Uses standard PyTorch PersonaLive wrapper
- `vid2vid_trt.py`: Uses TensorRT-optimized PersonaLive wrapper

Sources: [webcam/vid2vid.py:1-141](), [webcam/vid2vid_trt.py:1-140]()

## Architecture Overview

```mermaid
graph TB
    subgraph MainProcess["Main Process (FastAPI Server)"]
        PipelineClass["Pipeline Class"]
        InputQueue["input_queue<br/>(Queue)"]
        OutputQueue["output_queue<br/>(Queue)"]
        RefQueue["reference_queue<br/>(Queue)"]
        PrepareEvent["prepare_event<br/>(Event)"]
        StopEvent["stop_event<br/>(Event)"]
        RestartEvent["restart_event<br/>(Event)"]
    end
    
    subgraph WorkerProcess["Worker Process (daemon=True)"]
        GenerateFunc["generate_process()"]
        PersonaLiveWrapper["PersonaLive<br/>(wrapper or wrapper_trt)"]
        ChunkProcessor["Chunk Processing<br/>(chunk_size=4)"]
    end
    
    PipelineClass -->|"initialize"| InputQueue
    PipelineClass -->|"initialize"| OutputQueue
    PipelineClass -->|"initialize"| RefQueue
    PipelineClass -->|"initialize"| PrepareEvent
    PipelineClass -->|"initialize"| StopEvent
    PipelineClass -->|"initialize"| RestartEvent
    
    PipelineClass -->|"spawn daemon"| GenerateFunc
    
    InputQueue -->|"frames (tensors)"| GenerateFunc
    RefQueue -->|"reference image"| GenerateFunc
    GenerateFunc -->|"generated frames"| OutputQueue
    
    PrepareEvent -.->|"signal ready"| PipelineClass
    StopEvent -.->|"signal shutdown"| GenerateFunc
    RestartEvent -.->|"signal reset"| GenerateFunc
    
    GenerateFunc --> PersonaLiveWrapper
    PersonaLiveWrapper --> ChunkProcessor
    ChunkProcessor -->|"fuse_reference()"| PersonaLiveWrapper
    ChunkProcessor -->|"process_input()"| PersonaLiveWrapper
```

**Diagram: Multiprocessing Pipeline Architecture**

This diagram shows how the Pipeline class coordinates between the main process and worker process using queues and events for synchronization.

Sources: [webcam/vid2vid.py:50-71](), [webcam/vid2vid.py:111-141]()

## Pipeline Class Structure

Both `vid2vid.py` and `vid2vid_trt.py` define an identical `Pipeline` class with nested data models and methods for lifecycle management.

### Class Hierarchy

```mermaid
classDiagram
    class Pipeline {
        +Args args
        +torch.device device
        +Queue input_queue
        +Queue output_queue
        +Queue reference_queue
        +Event prepare_event
        +Event stop_event
        +Event restart_event
        +Process process
        +prepare()
        +accept_new_params(params)
        +fuse_reference(ref_image)
        +produce_outputs() List~Image~
        +close()
    }
    
    class Info {
        +str name
        +str input_mode
        +str page_content
    }
    
    class InputParams {
        +int width
        +int height
    }
    
    Pipeline ..> Info : nested class
    Pipeline ..> InputParams : nested class
    Pipeline --> Queue : manages 3 instances
    Pipeline --> Event : manages 3 instances
    Pipeline --> Process : spawns daemon
```

**Diagram: Pipeline Class Structure**

Sources: [webcam/vid2vid.py:36-110]()

### Nested Classes

#### Pipeline.Info

Provides metadata about the pipeline for the web interface.

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | "PersonaLive" | Display name for UI |
| `input_mode` | "image" | Specifies input type (frame-by-frame) |
| `page_content` | HTML string | Content displayed on web UI |

Sources: [webcam/vid2vid.py:37-40]()

#### Pipeline.InputParams

Defines configurable parameters, though currently both are disabled in the UI.

| Field | Type | Default | Constraints |
|-------|------|---------|-------------|
| `width` | `int` | 512 | disabled=True, hide=True |
| `height` | `int` | 512 | disabled=True, hide=True |

Sources: [webcam/vid2vid.py:42-48]()

## Multiprocessing Initialization

The `prepare()` method sets up the multiprocessing infrastructure.

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Q1 as input_queue
    participant Q2 as output_queue
    participant Q3 as reference_queue
    participant E as Events
    participant Worker as Worker Process
    
    Main->>Q1: Queue()
    Main->>Q2: Queue()
    Main->>Q3: Queue()
    Main->>E: Create Events (prepare, stop, restart)
    Main->>Worker: Process(target=generate_process, daemon=True)
    Main->>Worker: process.start()
    Worker->>Worker: Load PersonaLive model
    Worker->>E: prepare_event.set()
    E-->>Main: prepare_event.wait() returns
    Main->>Main: Pipeline ready
```

**Diagram: Pipeline Initialization Sequence**

The initialization follows these steps:

1. **Queue Creation** [webcam/vid2vid.py:56-58](): Three `Queue` objects are instantiated for bidirectional communication
2. **Event Creation** [webcam/vid2vid.py:60-62](): Three `Event` objects for process synchronization
3. **Process Spawn** [webcam/vid2vid.py:64-69](): A daemon process is created with `generate_process` as target
4. **Wait for Ready** [webcam/vid2vid.py:71](): Main process blocks until worker signals readiness via `prepare_event`

Sources: [webcam/vid2vid.py:55-71]()

## Worker Process Implementation

The `generate_process()` function runs in the isolated worker process and handles model inference.

### Initialization Phase

```python
# Worker process entry point signature
def generate_process(
    config_path,       # Path to PersonaLive config YAML
    prepare_event,     # Signal when model loaded
    restart_event,     # Signal to clear state
    stop_event,        # Signal to terminate
    input_queue,       # Receive frames from main
    output_queue,      # Send results to main
    reference_queue,   # Receive reference image
    device             # torch.device for inference
):
```

Sources: [webcam/vid2vid.py:111-119]()

### Execution Flow

```mermaid
stateDiagram-v2
    [*] --> LoadModel: Worker starts
    LoadModel --> WaitReference: torch.set_grad_enabled(False)<br/>PersonaLive(config_path, device)
    WaitReference --> FuseReference: reference_queue.get()
    FuseReference --> Ready: pipeline.fuse_reference()
    Ready --> CheckStop: prepare_event.set()
    
    CheckStop --> CheckRestart: stop_event not set
    CheckStop --> [*]: stop_event.is_set()
    
    CheckRestart --> ClearQueue: restart_event.is_set()
    CheckRestart --> WaitFrames: restart_event not set
    ClearQueue --> WaitFrames: clear_queue(input_queue)
    
    WaitFrames --> ReadFrames: read_images_from_queue()
    ReadFrames --> ProcessFrames: chunk_size=4 frames
    ProcessFrames --> PutResults: pipeline.process_input()
    PutResults --> CheckStop: output_queue.put()
```

**Diagram: Worker Process State Machine**

The worker follows this execution pattern:

1. **Disable Gradients** [webcam/vid2vid.py:120](): Inference-only mode
2. **Load Model** [webcam/vid2vid.py:121](): Instantiate `PersonaLive` wrapper (standard or TRT)
3. **Wait for Reference** [webcam/vid2vid.py:126](): Block until reference image provided
4. **Fuse Reference** [webcam/vid2vid.py:127](): Pre-process reference image for attention control
5. **Main Loop** [webcam/vid2vid.py:131-141]():
   - Check for stop signal
   - Check for restart signal (clear input queue if set)
   - Read 4 frames from input queue
   - Concatenate frames into batch
   - Process through PersonaLive
   - Put output frames into output queue

Sources: [webcam/vid2vid.py:111-141]()

## Queue-Based Communication

### Data Flow Through Queues

```mermaid
graph LR
    subgraph "Main Process Operations"
        AcceptParams["accept_new_params()"]
        FuseRef["fuse_reference()"]
        ProduceOut["produce_outputs()"]
    end
    
    subgraph "Queues"
        IQ["input_queue"]
        OQ["output_queue"]
        RQ["reference_queue"]
    end
    
    subgraph "Worker Operations"
        ReadRef["reference_queue.get()"]
        ReadFrames["read_images_from_queue()"]
        PutFrames["output_queue.put()"]
    end
    
    AcceptParams -->|"tensor (1,C,H,W)"| IQ
    FuseRef -->|"reference image"| RQ
    
    IQ -->|"blocking read<br/>chunk_size=4"| ReadFrames
    RQ -->|"blocking get<br/>once at startup"| ReadRef
    
    PutFrames -->|"numpy array<br/>per frame"| OQ
    OQ -->|"non-blocking<br/>qsize() iterations"| ProduceOut
```

**Diagram: Queue Data Flow**

### Input Queue

**Purpose**: Transfer webcam frames from main process to worker

**Data Format**: PyTorch tensors of shape `(1, 3, H, W)` with values in range `[-1, 1]`

**Producer**: `accept_new_params()` method [webcam/vid2vid.py:73-78]()
```python
if hasattr(params, "image"):
    image_pil = params.image.to(self.device).float() / 255.0
    image_pil = image_pil * 2. - 1.  # Normalize to [-1, 1]
    image_pil = image_pil.permute(2, 0, 1).unsqueeze(0)
    self.input_queue.put(image_pil)
```

**Consumer**: `read_images_from_queue()` utility [webcam/util.py:64-81]()
- Blocks until `chunk_size=4` frames are available
- Returns list of 4 tensors or None if stop event set

Sources: [webcam/vid2vid.py:73-78](), [webcam/vid2vid.py:136-137](), [webcam/util.py:64-81]()

### Output Queue

**Purpose**: Transfer generated frames from worker to main process

**Data Format**: NumPy arrays of shape `(H, W, 3)` with pixel values `[0, 255]`

**Producer**: Worker process [webcam/vid2vid.py:139-141]()
```python
video = pipeline.process_input(images)
for image in video:
    output_queue.put(image)
```

**Consumer**: `produce_outputs()` method [webcam/vid2vid.py:87-93]()
```python
qsize = self.output_queue.qsize()
results = []
for _ in range(qsize):
    results.append(array_to_image(self.output_queue.get()))
return results
```

Sources: [webcam/vid2vid.py:87-93](), [webcam/vid2vid.py:139-141]()

### Reference Queue

**Purpose**: Transfer reference portrait image for one-time initialization

**Data Format**: Image in format compatible with `PersonaLive.fuse_reference()`

**Producer**: `fuse_reference()` method [webcam/vid2vid.py:84-85]()

**Consumer**: Worker initialization [webcam/vid2vid.py:126-129]()
```python
reference_img = reference_queue.get()  # Blocking, one-time read
pipeline.fuse_reference(reference_img)
```

Sources: [webcam/vid2vid.py:84-85](), [webcam/vid2vid.py:126-129]()

## Event-Based Synchronization

### Event Types

| Event | Type | Direction | Purpose |
|-------|------|-----------|---------|
| `prepare_event` | `Event` | Worker → Main | Signal model loaded and ready |
| `stop_event` | `Event` | Main → Worker | Signal graceful shutdown requested |
| `restart_event` | `Event` | Main → Worker | Signal to reset state (clear queues) |

Sources: [webcam/vid2vid.py:60-62]()

### Event Usage Patterns

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Worker as Worker Process
    
    Note over Main,Worker: Initialization
    Main->>Worker: Start process
    Worker->>Worker: Load PersonaLive
    Worker->>Main: prepare_event.set()
    Main->>Main: prepare_event.wait() unblocks
    
    Note over Main,Worker: Normal Operation
    Main->>Worker: Put frames in input_queue
    Worker->>Main: Put results in output_queue
    
    Note over Main,Worker: Restart Requested
    Main->>Worker: restart_event.set()
    Worker->>Worker: Check restart_event.is_set()
    Worker->>Worker: clear_queue(input_queue)
    Worker->>Worker: restart_event.clear()
    
    Note over Main,Worker: Shutdown
    Main->>Worker: stop_event.set()
    Worker->>Worker: Check stop_event.is_set()
    Worker->>Worker: Exit main loop
```

**Diagram: Event Synchronization Patterns**

Sources: [webcam/vid2vid.py:60-62](), [webcam/vid2vid.py:71](), [webcam/vid2vid.py:131-134]()

## Image Format Conversions

The pipeline performs multiple format conversions to bridge web interface and model requirements.

### Conversion Pipeline

```mermaid
graph LR
    WebcamBytes["Webcam Frame<br/>(bytes from WebSocket)"]
    PILImage["PIL Image<br/>(RGB)"]
    TorchTensor["PyTorch Tensor<br/>(1,3,H,W)<br/>[-1,1]"]
    ModelOutput["Model Output<br/>NumPy Array<br/>(H,W,3)<br/>[0,255]"]
    OutputPIL["PIL Image<br/>(for JPEG encoding)"]
    
    WebcamBytes -->|"bytes_to_pil()"| PILImage
    PILImage -->|"accept_new_params()<br/>normalize & permute"| TorchTensor
    TorchTensor -->|"process_input()"| ModelOutput
    ModelOutput -->|"array_to_image()"| OutputPIL
```

**Diagram: Image Format Conversion Flow**

### Utility Functions

#### bytes_to_pil()

Converts WebSocket byte stream to PIL Image [webcam/util.py:25-27]():
```python
def bytes_to_pil(image_bytes: bytes) -> Image.Image:
    image = Image.open(io.BytesIO(image_bytes))
    return image
```

#### image_to_array()

Converts PIL Image to normalized NumPy array [webcam/util.py:100-110]():
```python
def image_to_array(
        image: Image.Image,
        width: int,
        height: int,
        normalize: bool = True
    ) -> np.ndarray:
        image = image.convert("RGB").resize((width, height))
        image_array = np.array(image)
        if normalize:
            image_array = image_array / 127.5 - 1.0  # [0,255] → [-1,1]
        return image_array
```

#### array_to_image()

Converts NumPy array to PIL Image [webcam/util.py:113-118]():
```python
def array_to_image(image_array: np.ndarray, normalize: bool = True) -> Image.Image:
    if normalize:
        image_array = image_array * 255.0
    image_array = image_array.astype(np.uint8)
    image = Image.fromarray(image_array)
    return image
```

Sources: [webcam/util.py:25-27](), [webcam/util.py:100-118]()

## Lifecycle Management

### Graceful Shutdown

The `close()` method ensures clean process termination [webcam/vid2vid.py:95-109]():

```mermaid
stateDiagram-v2
    [*] --> SetStopEvent: close() called
    SetStopEvent --> JoinWithTimeout: stop_event.set()
    JoinWithTimeout --> CheckAlive: join(timeout=1.0)
    
    CheckAlive --> Success: Process terminated
    CheckAlive --> Terminate: Still alive
    
    Terminate --> JoinAgain: process.terminate()
    JoinAgain --> CheckAlive2: join(timeout=0.5)
    
    CheckAlive2 --> Success: Process terminated
    CheckAlive2 --> Kill: Still alive
    
    Kill --> Success: process.kill()
    Success --> [*]
```

**Diagram: Process Shutdown State Machine**

The shutdown follows a three-tier approach:

1. **Graceful Signal** [webcam/vid2vid.py:96-97](): Set `stop_event` and wait 1.0s
2. **SIGTERM** [webcam/vid2vid.py:103-104](): Send terminate signal and wait 0.5s
3. **SIGKILL** [webcam/vid2vid.py:107-108](): Force kill if still alive

Sources: [webcam/vid2vid.py:95-109]()

### State Reset

The restart mechanism allows clearing accumulated state without reloading the model [webcam/vid2vid.py:80-82]():

```python
if hasattr(params, "restart") and params.restart:
    self.restart_event.set()
    clear_queue(self.output_queue)
```

Worker process handles restart [webcam/vid2vid.py:132-134]():
```python
if restart_event.is_set():
    clear_queue(input_queue)
    restart_event.clear()
```

The `clear_queue()` utility drains all pending items [webcam/util.py:95-97]():
```python
def clear_queue(queue):
    while queue.qsize() > 0:
        queue.get()
```

Sources: [webcam/vid2vid.py:80-82](), [webcam/vid2vid.py:132-134](), [webcam/util.py:95-97]()

## Standard vs TensorRT Implementation

The two pipeline implementations are functionally identical with one critical difference:

| Aspect | vid2vid.py | vid2vid_trt.py |
|--------|-----------|----------------|
| **Import** | `from src.wrapper import PersonaLive` | `from src.wrapper_trt import PersonaLive` |
| **Backend** | PyTorch native models | TensorRT engines |
| **Performance** | Baseline speed | ~2x faster inference |
| **Setup Required** | Model weights only | TensorRT engine build (~20 min) |
| **GPU Requirement** | Any CUDA GPU | NVIDIA GPU with TensorRT support |
| **Code Structure** | Lines 1-141 identical | Lines 1-140 identical |

Sources: [webcam/vid2vid.py:20](), [webcam/vid2vid_trt.py:20]()

### When to Use Each

**Use vid2vid.py** when:
- Quick setup is priority
- TensorRT build time is prohibitive
- Testing or development
- Non-NVIDIA GPU

**Use vid2vid_trt.py** when:
- Maximum performance required
- Production deployment
- Real-time streaming critical
- NVIDIA GPU available

For TensorRT optimization details, see [TensorRT Optimization](#4.3).

## Pipeline Discovery

The web server uses dynamic pipeline loading through `get_pipeline_class()` [webcam/util.py:11-22]():

```python
def get_pipeline_class(pipeline_name: str) -> ModuleType:
    try:
        module = import_module(f"pipelines.{pipeline_name}")
    except ModuleNotFoundError:
        raise ValueError(f"Pipeline {pipeline_name} module not found")

    pipeline_class = getattr(module, "Pipeline", None)

    if pipeline_class is None:
        raise ValueError(f"'Pipeline' class not found in module '{pipeline_name}'.")

    return pipeline_class
```

This allows selecting between implementations at runtime by specifying:
- `pipeline_name="vid2vid"` for standard PyTorch
- `pipeline_name="vid2vid_trt"` for TensorRT

Sources: [webcam/util.py:11-22]()

## Summary

The pipeline integration layer provides a clean abstraction over PersonaLive's video generation capabilities, enabling:

1. **Process Isolation**: Model inference runs in dedicated worker process to avoid GIL bottlenecks
2. **Asynchronous Communication**: Three queues enable non-blocking data transfer between processes
3. **Lifecycle Management**: Events coordinate initialization, restart, and graceful shutdown
4. **Format Translation**: Utilities handle conversions between web formats and model requirements
5. **Flexible Backend**: Identical interface supports both PyTorch and TensorRT backends

The architecture ensures that the web server remains responsive while PersonaLive performs computationally intensive video generation, with the chunk size of 4 frames balancing latency and throughput for real-time streaming.

Sources: [webcam/vid2vid.py:1-141](), [webcam/vid2vid_trt.py:1-140](), [webcam/util.py:1-118]()

---

# Page: Video-to-Video Pipeline

# Video-to-Video Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- webcam/vid2vid.py
- webcam/vid2vid_trt.py

</details>



## Purpose and Scope

This document describes the video-to-video pipeline implementation used for real-time portrait animation streaming in PersonaLive. The pipeline provides a multiprocessing-based architecture that separates model inference from the main web server process, enabling non-blocking real-time video generation with queue-based frame management and event-driven control.

The video-to-video pipeline is specifically used for **online inference mode** via the web interface. For offline batch processing, see [Offline Inference](#4.1). For details on the PersonaLive model wrappers that this pipeline orchestrates, see [PersonaLive Wrappers](#6.2). For a broader discussion of the multiprocessing design patterns, see [Multiprocessing Architecture](#6.3).

**Sources:** [webcam/vid2vid.py:1-160](), [webcam/vid2vid_trt.py:1-160]()

## Overview

The video-to-video pipeline is implemented through two nearly identical modules that differ only in their acceleration backend:

| Module | Wrapper | Acceleration | File |
|--------|---------|--------------|------|
| Standard | `src.wrapper.PersonaLive` | PyTorch + optional xformers | [webcam/vid2vid.py]() |
| TensorRT | `src.wrapper_trt.PersonaLive` | TensorRT engines | [webcam/vid2vid_trt.py]() |

Both implementations provide the same `Pipeline` class interface, making them interchangeable from the web server's perspective. The pipeline creates a daemon process that runs the PersonaLive model independently, communicating through multiprocessing queues and events.

**Sources:** [webcam/vid2vid.py:1-21](), [webcam/vid2vid_trt.py:1-21]()

## Pipeline Class Structure

```mermaid
graph TB
    subgraph Pipeline["Pipeline Class"]
        Info["Info (BaseModel)<br/>name, input_mode, page_content"]
        InputParams["InputParams (BaseModel)<br/>width=512, height=512"]
        
        subgraph Queues["Multiprocessing Queues"]
            InputQ["input_queue<br/>Driving frames"]
            OutputQ["output_queue<br/>Generated frames"]
            RefQ["reference_queue<br/>Reference images"]
        end
        
        subgraph Events["Multiprocessing Events"]
            PrepareE["prepare_event<br/>Initialization signal"]
            StopE["stop_event<br/>Shutdown signal"]
            RestartE["restart_event<br/>Clear input queue"]
            ResetE["reset_event<br/>Reset model state"]
        end
        
        subgraph Process["Worker Process"]
            GenProc["generate_process()<br/>Daemon process"]
            PLWrapper["PersonaLive wrapper<br/>Model inference"]
        end
    end
    
    Info -.metadata.-> Pipeline
    InputParams -.schema.-> Pipeline
    
    InputQ --> GenProc
    OutputQ --> GenProc
    RefQ --> GenProc
    
    PrepareE -.sync.-> GenProc
    StopE -.sync.-> GenProc
    RestartE -.sync.-> GenProc
    ResetE -.sync.-> GenProc
    
    GenProc --> PLWrapper
```

**Diagram: Pipeline Class Structure**

The `Pipeline` class encapsulates all components needed for asynchronous video generation:

- **Nested Classes**: `Info` and `InputParams` are Pydantic models that provide metadata and parameter validation
- **Queues**: Three `multiprocessing.Queue` objects handle bidirectional frame transfer and reference image upload
- **Events**: Four `multiprocessing.Event` objects provide control signals for process coordination
- **Worker Process**: A daemon process running `generate_process()` that hosts the PersonaLive model

**Sources:** [webcam/vid2vid.py:36-72](), [webcam/vid2vid_trt.py:36-72]()

### Nested Classes

The `Pipeline.Info` class provides metadata used by the web interface:

```python
class Info(BaseModel):
    name: str = "PersonaLive"
    input_mode: str = "image"
    page_content: str = page_content
```

The `Pipeline.InputParams` class defines the input image dimensions (fixed at 512×512):

```python
class InputParams(BaseModel):
    width: int = Field(512, min=2, max=15, title="Width", disabled=True, hide=True, id="width")
    height: int = Field(512, min=2, max=15, title="Height", disabled=True, hide=True, id="height")
```

**Sources:** [webcam/vid2vid.py:37-48](), [webcam/vid2vid_trt.py:37-48]()

## Multiprocessing Architecture

```mermaid
graph LR
    subgraph MainProcess["Main Process (FastAPI Server)"]
        Pipeline["Pipeline instance"]
        AcceptParams["accept_new_params()"]
        ProduceOut["produce_outputs()"]
        FuseRef["fuse_reference()"]
        Close["close()"]
    end
    
    subgraph WorkerProcess["Worker Process (Daemon)"]
        GenProc["generate_process()"]
        PLModel["PersonaLive model"]
        MainLoop["Processing loop"]
    end
    
    subgraph QueueSystem["Queue-based IPC"]
        IQ["input_queue"]
        OQ["output_queue"]
        RQ["reference_queue"]
    end
    
    subgraph EventSystem["Event-based IPC"]
        PE["prepare_event"]
        SE["stop_event"]
        RE["restart_event"]
        RSE["reset_event"]
    end
    
    AcceptParams -->|put frames| IQ
    FuseRef -->|put reference| RQ
    ProduceOut -->|get_nowait| OQ
    Close -->|set| SE
    
    IQ -->|get| MainLoop
    OQ -->|put| MainLoop
    RQ -->|get| GenProc
    
    PE -.wait.-> Pipeline
    PE -.set.-> GenProc
    SE -.is_set.-> MainLoop
    RE -.is_set/clear.-> MainLoop
    RSE -.is_set/clear.-> MainLoop
    
    GenProc --> PLModel
    PLModel --> MainLoop
```

**Diagram: Multiprocessing Communication Architecture**

The pipeline separates the FastAPI web server (main process) from the model inference (worker process) to prevent blocking. This design allows the web server to remain responsive while intensive GPU computations occur in parallel.

**Key Design Principles:**

1. **Process Isolation**: The worker process runs as a daemon, automatically terminated when the main process exits
2. **Asynchronous Communication**: Queues enable non-blocking frame transfers between processes
3. **Event Synchronization**: Events provide lightweight control signals without data transfer
4. **Graceful Shutdown**: Multi-stage shutdown with timeouts ensures clean resource release

**Sources:** [webcam/vid2vid.py:50-72](), [webcam/vid2vid.py:103-117]()

### Process Initialization

The `prepare()` method creates the worker process:

```python
def prepare(self):
    self.input_queue = Queue()
    self.output_queue = Queue()
    self.reference_queue = Queue()

    self.prepare_event = Event()
    self.stop_event = Event()
    self.restart_event = Event()
    self.reset_event = Event()

    self.process = Process(
        target=generate_process,
        args=(self.args, self.prepare_event, self.restart_event, self.stop_event, 
              self.reset_event, self.input_queue, self.output_queue, 
              self.reference_queue, self.device),
        daemon=True
    )
    self.process.start()
    self.processes = [self.process]
    self.prepare_event.wait()  # Block until worker signals ready
```

The `prepare_event.wait()` call blocks the constructor until the worker process has loaded the model and is ready to accept frames.

**Sources:** [webcam/vid2vid.py:55-72](), [webcam/vid2vid_trt.py:55-72]()

## Queue Management

The pipeline uses three distinct queues for different data flows:

| Queue | Direction | Purpose | Data Type |
|-------|-----------|---------|-----------|
| `input_queue` | Main → Worker | Driving video frames | `torch.Tensor` (1×3×512×512) |
| `output_queue` | Worker → Main | Generated video frames | `numpy.ndarray` (512×512×3) |
| `reference_queue` | Main → Worker | Reference portrait images | `torch.Tensor` (1×3×512×512) |

### input_queue

The input queue receives normalized driving frames from the web server:

```python
def accept_new_params(self, params: "Pipeline.InputParams"):
    if hasattr(params, "image"):
        image_pil = params.image.to(self.device).float() / 255.0
        image_pil = image_pil * 2. - 1.  # Normalize to [-1, 1]
        image_pil = image_pil.permute(2, 0, 1).unsqueeze(0)  # HWC → BCHW
        self.input_queue.put(image_pil)
```

The worker process batches frames into chunks of 4 for efficient processing:

```python
chunk_size = 4
images = read_images_from_queue(input_queue, chunk_size, device, reset_event)
images = torch.cat(images, dim=0)  # Concatenate into batch
```

**Sources:** [webcam/vid2vid.py:78-83](), [webcam/vid2vid.py:131-156]()

### output_queue

The output queue transfers generated frames back to the main process:

```python
def produce_outputs(self) -> List[Image.Image]:
    results = []
    try:
        while True:
            data = self.output_queue.get_nowait()  # Non-blocking
            results.append(array_to_image(data))
    except queue.Empty:
        pass
    return results
```

The worker populates this queue after processing:

```python
video = pipeline.process_input(images)
for image in video:
    output_queue.put(image)
```

**Sources:** [webcam/vid2vid.py:92-101](), [webcam/vid2vid.py:158-160]()

### reference_queue

The reference queue handles reference image uploads. The worker blocks on this queue until a reference is provided before starting the main loop:

```python
reference_img = reference_queue.get()  # Blocking call
pipeline.fuse_reference(reference_img)
```

The main process pushes references through the `fuse_reference()` method:

```python
def fuse_reference(self, ref_image):
    self.reference_queue.put(ref_image)
```

**Sources:** [webcam/vid2vid.py:89-90](), [webcam/vid2vid.py:135-137]()

## Event-Based Control

The pipeline uses four multiprocessing events for control flow:

```mermaid
stateDiagram-v2
    [*] --> Initializing: Process starts
    Initializing --> WaitingReference: prepare_event.set()
    WaitingReference --> Processing: Reference received
    Processing --> Processing: Normal frame processing
    Processing --> Clearing: restart_event.is_set()
    Clearing --> Processing: Input queue cleared
    Processing --> Resetting: reset_event.is_set()
    Resetting --> WaitingReference: Model reset, new reference
    Processing --> Shutdown: stop_event.is_set()
    Shutdown --> [*]
```

**Diagram: Event-Driven State Machine**

### prepare_event

Signals that the worker process has completed model initialization and is ready to receive frames.

- **Set by:** Worker process after loading PersonaLive model [webcam/vid2vid.py:133]()
- **Waited by:** Main process during `prepare()` [webcam/vid2vid.py:72]()

### stop_event

Signals graceful shutdown of the worker process.

- **Set by:** Main process during `close()` [webcam/vid2vid.py:105]()
- **Checked by:** Worker process on each loop iteration [webcam/vid2vid.py:139]()

### restart_event

Signals that the input queue should be cleared without resetting model state.

- **Set by:** Main process when `params.restart` is true [webcam/vid2vid.py:85-87]()
- **Checked by:** Worker process at loop start [webcam/vid2vid.py:140-142]()

### reset_event

Signals full model reset, requiring a new reference image.

- **Set by:** Main process via `reset()` method [webcam/vid2vid.py:75]()
- **Checked by:** Worker during frame reading [webcam/vid2vid.py:145-154]()

**Sources:** [webcam/vid2vid.py:60-63](), [webcam/vid2vid.py:74-76](), [webcam/vid2vid.py:85-87](), [webcam/vid2vid.py:139-154]()

## Main Processing Loop

The `generate_process()` function implements the worker's main processing logic:

```mermaid
graph TB
    Start["Process starts"]
    Init["Load PersonaLive model<br/>torch.set_grad_enabled(False)"]
    Signal["prepare_event.set()"]
    WaitRef["reference_queue.get()<br/>(blocking)"]
    FuseRef["pipeline.fuse_reference()"]
    
    LoopStart["Main loop starts"]
    CheckStop{"stop_event<br/>is_set?"}
    CheckRestart{"restart_event<br/>is_set?"}
    ClearInput["clear_queue(input_queue)"]
    ReadFrames["read_images_from_queue()<br/>chunk_size=4"]
    CheckReset{"reset_event<br/>is_set?"}
    
    ResetPath["pipeline.reset()<br/>clear_queue(input_queue)<br/>clear_queue(reference_queue)"]
    WaitNewRef["reference_queue.get()"]
    FuseNewRef["pipeline.fuse_reference()"]
    
    Process["images = torch.cat(images)<br/>video = pipeline.process_input(images)"]
    OutputFrames["for image in video:<br/>output_queue.put(image)"]
    
    End["Process exits"]
    
    Start --> Init
    Init --> Signal
    Signal --> WaitRef
    WaitRef --> FuseRef
    FuseRef --> LoopStart
    
    LoopStart --> CheckStop
    CheckStop -->|Yes| End
    CheckStop -->|No| CheckRestart
    CheckRestart -->|Yes| ClearInput
    CheckRestart -->|No| ReadFrames
    ClearInput --> ReadFrames
    ReadFrames --> CheckReset
    CheckReset -->|Yes| ResetPath
    CheckReset -->|No| Process
    ResetPath --> WaitNewRef
    WaitNewRef --> FuseNewRef
    FuseNewRef --> LoopStart
    Process --> OutputFrames
    OutputFrames --> LoopStart
```

**Diagram: Generate Process Flow**

### Initialization Phase

The worker process begins by loading the PersonaLive model and disabling gradient computation:

```python
def generate_process(args, prepare_event, restart_event, stop_event, reset_event,
                     input_queue, output_queue, reference_queue, device): 
    torch.set_grad_enabled(False)
    pipeline = PersonaLive(args, device)
    chunk_size = 4
    
    prepare_event.set()  # Signal ready to main process
```

**Sources:** [webcam/vid2vid.py:119-133]()

### Reference Fusion Phase

The worker blocks until a reference image is provided:

```python
reference_img = reference_queue.get()  # Blocking
pipeline.fuse_reference(reference_img)
print('fuse reference done')
```

This ensures the model has a reference portrait before processing driving frames.

**Sources:** [webcam/vid2vid.py:135-137]()

### Main Processing Loop

The worker continuously processes driving frames until the stop event is set:

```python
while not stop_event.is_set():
    if restart_event.is_set():
        clear_queue(input_queue)
        restart_event.clear()
    
    print("input_queue size = ", input_queue.qsize())
    images = read_images_from_queue(input_queue, chunk_size, device, reset_event)
    
    if reset_event.is_set():
        pipeline.reset()
        clear_queue(input_queue)
        clear_queue(reference_queue)
        print('Waiting for reference image...')
        reference_img = reference_queue.get()
        pipeline.fuse_reference(reference_img)
        print('Fuse reference image done')
        reset_event.clear()
        continue

    images = torch.cat(images, dim=0)
    
    video = pipeline.process_input(images)
    for image in video:
        output_queue.put(image)
```

**Key Processing Steps:**

1. **Restart Handling**: Clear input queue if restart requested
2. **Frame Batching**: Read up to 4 frames from input queue
3. **Reset Handling**: Full model reset and re-fusion if requested
4. **Batch Processing**: Concatenate frames and pass to PersonaLive wrapper
5. **Output Distribution**: Push generated frames to output queue individually

**Sources:** [webcam/vid2vid.py:139-160]()

## API Methods

### accept_new_params()

Processes incoming frames from the web server:

```python
def accept_new_params(self, params: "Pipeline.InputParams"):
    if hasattr(params, "image"):
        image_pil = params.image.to(self.device).float() / 255.0
        image_pil = image_pil * 2. - 1. 
        image_pil = image_pil.permute(2, 0, 1).unsqueeze(0)
        self.input_queue.put(image_pil)

    if hasattr(params, "restart") and params.restart:
        self.restart_event.set()
        clear_queue(self.output_queue)
```

Normalizes frames to [-1, 1] range and converts from HWC to BCHW format before queuing.

**Sources:** [webcam/vid2vid.py:78-87]()

### fuse_reference()

Uploads a reference portrait image to the worker:

```python
def fuse_reference(self, ref_image):
    self.reference_queue.put(ref_image)
```

This is called by the web server when a user uploads a reference image via the HTTP API.

**Sources:** [webcam/vid2vid.py:89-90]()

### produce_outputs()

Retrieves all available generated frames from the output queue:

```python
def produce_outputs(self) -> List[Image.Image]:
    results = []
    try:
        while True:
            data = self.output_queue.get_nowait()
            results.append(array_to_image(data))
    except queue.Empty:
        pass
    return results
```

Uses non-blocking `get_nowait()` to avoid stalling the web server.

**Sources:** [webcam/vid2vid.py:92-101]()

### reset()

Triggers complete model reset and clears the output queue:

```python
def reset(self):
    self.reset_event.set()
    clear_queue(self.output_queue)
```

The worker will reset internal state and request a new reference image.

**Sources:** [webcam/vid2vid.py:74-76]()

### close()

Performs graceful shutdown with fallback termination:

```python
def close(self):
    print("Setting stop event...")
    self.stop_event.set()

    print("Waiting for processes to terminate...")
    for i, process in enumerate(self.processes):
        process.join(timeout=1.0)
        if process.is_alive():
            print(f"Process {i} didn't terminate gracefully, forcing termination")
            process.terminate()
            process.join(timeout=0.5)
            if process.is_alive():
                print(f"Force killing process {i}")
                process.kill()
    print("Pipeline closed successfully")
```

Shutdown strategy:
1. Set stop event (1 second grace period)
2. Send SIGTERM (0.5 second grace period)
3. Send SIGKILL (forceful)

**Sources:** [webcam/vid2vid.py:103-117]()

## Implementation Variants

PersonaLive provides two functionally identical pipeline implementations:

### Standard PyTorch Pipeline

File: [webcam/vid2vid.py]()

Import: `from src.wrapper import PersonaLive`

**Features:**
- Standard PyTorch inference
- Optional xformers acceleration (configured in wrapper)
- Wider hardware compatibility
- Slower inference speed

**Sources:** [webcam/vid2vid.py:20]()

### TensorRT Pipeline

File: [webcam/vid2vid_trt.py]()

Import: `from src.wrapper_trt import PersonaLive`

**Features:**
- TensorRT engine inference
- ~2× faster than PyTorch
- Requires device-specific engine build
- More memory efficient

**Sources:** [webcam/vid2vid_trt.py:20]()

### Selecting a Pipeline

The web server chooses which pipeline to load based on the `--acceleration` flag:

```bash
# Standard PyTorch
python inference_online.py --acceleration none

# TensorRT optimized
python inference_online.py --acceleration tensorrt
```

Both implementations expose identical public APIs, making them drop-in replacements for each other.

**Sources:** [webcam/vid2vid.py:1-160](), [webcam/vid2vid_trt.py:1-160]()

## Integration with Web Server

The pipeline integrates with the FastAPI server (see [Backend Architecture](#5.1)) through the following workflow:

```mermaid
sequenceDiagram
    participant User
    participant FastAPI
    participant Pipeline
    participant Worker
    participant PersonaLive

    User->>FastAPI: POST /api/upload_reference_image
    FastAPI->>Pipeline: fuse_reference(ref_image)
    Pipeline->>Worker: reference_queue.put()
    Worker->>PersonaLive: fuse_reference()
    
    loop Real-time Streaming
        User->>FastAPI: WebSocket frame
        FastAPI->>Pipeline: accept_new_params(frame)
        Pipeline->>Worker: input_queue.put()
        Worker->>PersonaLive: process_input(batch)
        PersonaLive->>Worker: generated frames
        Worker->>Pipeline: output_queue.put()
        FastAPI->>Pipeline: produce_outputs()
        Pipeline->>FastAPI: List[Image]
        FastAPI->>User: WebSocket response
    end
    
    User->>FastAPI: Connection close
    FastAPI->>Pipeline: close()
    Pipeline->>Worker: stop_event.set()
    Worker->>Worker: Graceful exit
```

**Diagram: Pipeline Integration Sequence**

The pipeline acts as an intermediary layer that decouples the synchronous HTTP/WebSocket handlers from the asynchronous GPU inference process. This architecture enables the web server to handle multiple users concurrently (each with their own Pipeline instance) while maintaining responsive behavior.

**Sources:** [webcam/vid2vid.py:36-160]()

---

# Page: PersonaLive Wrappers

# PersonaLive Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/wrapper.py
- src/wrapper_trt.py

</details>



## Purpose and Scope

The PersonaLive wrapper classes provide the primary interface for portrait animation inference. These wrappers encapsulate all model components (VAE, UNets, encoders, etc.), handle initialization and weight loading, manage reference image fusion, and orchestrate the frame-by-frame generation process. Two implementations are provided: a standard PyTorch version (`wrapper.py`) and a TensorRT-optimized version (`wrapper_trt.py`).

For information about the video-to-video pipeline that uses these wrappers, see [Video-to-Video Pipeline](#6.1). For details on multiprocessing communication between pipeline and wrapper, see [Multiprocessing Architecture](#6.3). For model component architecture, see [Model Components](#3.2).

---

## Wrapper Architecture Overview

```mermaid
graph TB
    subgraph "Pipeline Layer"
        OfflinePipeline["Pose2VideoPipeline<br/>(inference_offline.py)"]
        OnlinePipeline["Pipeline<br/>(vid2vid.py / vid2vid_trt.py)"]
    end
    
    subgraph "Wrapper Layer"
        StandardWrapper["PersonaLive<br/>(src/wrapper.py)"]
        TRTWrapper["PersonaLive<br/>(src/wrapper_trt.py)"]
    end
    
    subgraph "Standard Inference Path"
        RefUNet2D["Reference UNet 2D<br/>UNet2DConditionModel"]
        DenUNet3D["Denoising UNet 3D<br/>UNet3DConditionModel"]
        RefWriter["ReferenceAttentionControl<br/>mode=write"]
        RefReader["ReferenceAttentionControl<br/>mode=read"]
    end
    
    subgraph "TensorRT Inference Path"
        TRTEngine["TensorRT Engine<br/>EngineModel<br/>unet_work.engine"]
        TRTRefUNet["Reference UNet 2D<br/>UNet2DConditionModel"]
    end
    
    subgraph "Shared Components"
        VAE["VAE<br/>AutoencoderKL"]
        CLIP["CLIP<br/>CLIPVisionModelWithProjection"]
        MotEnc["Motion Encoder<br/>MotEncoder"]
        PoseGuide["Pose Guider<br/>PoseGuider"]
        PoseEnc["Motion Extractor<br/>MotionExtractor"]
        Scheduler["DDIM Scheduler<br/>DDIMScheduler"]
    end
    
    OfflinePipeline --> StandardWrapper
    OnlinePipeline --> StandardWrapper
    OnlinePipeline --> TRTWrapper
    
    StandardWrapper --> RefUNet2D
    StandardWrapper --> DenUNet3D
    StandardWrapper --> RefWriter
    StandardWrapper --> RefReader
    
    TRTWrapper --> TRTEngine
    TRTWrapper --> TRTRefUNet
    
    StandardWrapper --> VAE
    StandardWrapper --> CLIP
    StandardWrapper --> MotEnc
    StandardWrapper --> PoseGuide
    StandardWrapper --> PoseEnc
    StandardWrapper --> Scheduler
    
    TRTWrapper --> VAE
    TRTWrapper --> CLIP
    TRTWrapper --> MotEnc
    TRTWrapper --> PoseGuide
    TRTWrapper --> PoseEnc
    TRTWrapper --> Scheduler
```

**Wrapper Architecture: Standard and TensorRT Paths**

The wrapper layer abstracts model initialization and inference orchestration. Both implementations expose the same interface (`__init__`, `fuse_reference`, `process_input`, `reset`) but differ in their inference paths. The standard wrapper uses separate PyTorch UNet models with attention control modules, while the TensorRT wrapper uses a fused engine for the denoising UNet operations.

**Sources:** [src/wrapper.py:1-406](), [src/wrapper_trt.py:1-348]()

---

## Class Structure and Interface

Both `PersonaLive` class implementations provide the same public interface:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `__init__(args, device)` | Initialize models, load weights, configure inference parameters | Pipeline constructor |
| `fuse_reference(ref_image)` | Process reference portrait, extract features, prepare for generation | Pipeline before streaming |
| `process_input(images)` | Process driving frames, generate animated output frames | Pipeline main loop |
| `reset()` | Clear internal state, prepare for new sequence | Pipeline reset handler |
| `enable_xformers_memory_efficient_attention()` | Enable memory-efficient attention (optional) | Called in `__init__` |

```mermaid
graph LR
    subgraph "PersonaLive Class (Both Implementations)"
        Init["__init__<br/>(args, device)"]
        Fuse["fuse_reference<br/>(ref_image: PIL.Image)"]
        Process["process_input<br/>(images: Tensor)"]
        Reset["reset()"]
        Xformers["enable_xformers_memory_efficient_attention()"]
    end
    
    subgraph "Internal State"
        FirstFrame["first_frame: bool"]
        MotionBank["motion_bank: Tensor"]
        Count["count: int"]
        NumKHF["num_khf: int"]
        LatentsPile["latents_pile: deque"]
        PosePile["pose_pile: deque"]
        MotionPile["motion_pile: deque"]
    end
    
    Init --> Fuse
    Fuse --> Process
    Process --> Process
    Reset --> Fuse
    
    Process -.updates.-> FirstFrame
    Process -.updates.-> MotionBank
    Process -.updates.-> Count
    Process -.updates.-> NumKHF
    Process -.updates.-> LatentsPile
    Process -.updates.-> PosePile
    Process -.updates.-> MotionPile
```

**PersonaLive Class Interface and State Management**

The wrapper maintains internal state across frames to enable temporal consistency and adaptive keyframe management. The `first_frame` flag triggers special initialization logic. Deques (`latents_pile`, `pose_pile`, `motion_pile`) implement the sliding window mechanism for temporal processing.

**Sources:** [src/wrapper.py:29-158](), [src/wrapper_trt.py:31-139]()

---

## Initialization Process

The `__init__` method performs extensive setup, loading all model components and configuring inference parameters:

```mermaid
graph TB
    Start["__init__(args, device)"] --> LoadConfig["Load Configuration<br/>OmegaConf.load(config_path)"]
    LoadConfig --> SetDevice["Set Device & Dtype<br/>cuda/cpu, fp16/fp32"]
    
    SetDevice --> LoadPoseGuider["Load Pose Guider<br/>PoseGuider()<br/>pose_guider_path"]
    LoadPoseGuider --> LoadMotEnc["Load Motion Encoder<br/>MotEncoder()<br/>motion_encoder_path"]
    LoadMotEnc --> LoadPoseEnc["Load Motion Extractor<br/>MotionExtractor(num_kp=21)<br/>pose_encoder_path"]
    
    LoadPoseEnc --> LoadRefUNet["Load Reference UNet<br/>UNet2DConditionModel<br/>reference_unet_weight_path"]
    LoadRefUNet --> LoadDenUNet{"Standard or TensorRT?"}
    
    LoadDenUNet -->|Standard| LoadDenUNet3D["Load Denoising UNet<br/>UNet3DConditionModel<br/>denoising_unet_path<br/>temporal_module_path"]
    LoadDenUNet -->|TensorRT| LoadTRTEngine["Load TensorRT Engine<br/>EngineModel<br/>tensorrt_target_model"]
    
    LoadDenUNet3D --> CreateAttention["Create Attention Control<br/>ReferenceAttentionControl<br/>mode=write, mode=read"]
    LoadTRTEngine --> CreateAttention
    
    CreateAttention --> LoadVAE["Load VAE<br/>AutoencoderKL<br/>vae_model_path"]
    LoadVAE --> LoadCLIP["Load CLIP Encoder<br/>CLIPVisionModelWithProjection<br/>image_encoder_path"]
    
    LoadCLIP --> InitScheduler["Initialize Scheduler<br/>DDIMScheduler<br/>timesteps=[999,666,333,0]"]
    InitScheduler --> InitProcessors["Initialize Image Processors<br/>VaeImageProcessor<br/>CLIPImageProcessor"]
    
    InitProcessors --> CallReset["Call reset()"]
    CallReset --> TryXformers["Try enable_xformers<br/>(optional)"]
    TryXformers --> End["Ready for Inference"]
```

**Initialization Sequence: Model Loading and Configuration**

The initialization follows a specific order: configuration loading, device setup, model component loading (pose guider, encoders, UNets), attention control setup, auxiliary models (VAE, CLIP), scheduler configuration, and finally state reset. The TensorRT path replaces the standard denoising UNet with a fused engine.

**Sources:** [src/wrapper.py:30-143](), [src/wrapper_trt.py:32-129]()

### Key Initialization Parameters

The configuration specifies critical parameters loaded during initialization:

| Parameter | Location in Config | Purpose |
|-----------|-------------------|---------|
| `temporal_window_size` | `cfg.temporal_window_size` | Number of frames processed per window (typically 1) |
| `temporal_adaptive_step` | `cfg.temporal_adaptive_step` | Number of temporal steps for sliding window |
| `num_inference_steps` | `cfg.num_inference_steps` | DDIM denoising steps (typically 4) |
| `batch_size` | `cfg.batch_size` | Batch size for processing |
| `dtype` | `cfg.dtype` | Precision: fp16 or fp32 |
| `reference_image_height` | `cfg.reference_image_height` | Reference image processing height |
| `reference_image_width` | `cfg.reference_image_width` | Reference image processing width |

**Sources:** [src/wrapper.py:37-55](), [src/wrapper_trt.py:39-54]()

---

## Reference Fusion Process

The `fuse_reference` method processes the reference portrait image and extracts multi-modal features used throughout generation:

```mermaid
graph TB
    Input["fuse_reference(ref_image)<br/>PIL.Image input"] --> ProcessCLIP["CLIP Processing<br/>CLIPImageProcessor.preprocess<br/>CLIPVisionModelWithProjection"]
    
    ProcessCLIP --> CLIPEmbeds["clip_image_embeds<br/>Image embeddings (1, 768)"]
    CLIPEmbeds --> EncoderStates["encoder_hidden_states<br/>Unsqueeze to (1, 1, 768)"]
    
    Input --> ProcessVAE["VAE Processing<br/>VaeImageProcessor.preprocess<br/>height, width resize"]
    ProcessVAE --> EncodeVAE["vae.encode()<br/>latent_dist.mean"]
    EncodeVAE --> RefLatents["ref_image_latents<br/>Scale by 0.18215"]
    
    EncoderStates --> RefUNetPass["Reference UNet Pass<br/>reference_unet(latents, t=0,<br/>encoder_hidden_states)"]
    RefLatents --> RefUNetPass
    
    RefUNetPass --> AttentionWrite{"Standard or TensorRT?"}
    
    AttentionWrite -->|Standard| WriteRead["ReferenceAttentionControl<br/>Writer stores features<br/>Reader.update(Writer)"]
    AttentionWrite -->|TensorRT| Prefill["EngineModel.prefill()<br/>Store hidden states<br/>in TensorRT buffers"]
    
    Input --> ProcessCond["Conditional Processing<br/>VaeImageProcessor.preprocess<br/>256x256, normalize"]
    ProcessCond --> RefCondTensor["ref_cond_tensor<br/>Normalized to [0,1]"]
    
    RefCondTensor --> Store["Store for first frame:<br/>self.ref_cond_tensor<br/>self.ref_image_tensor<br/>self.ref_image_latents"]
    WriteRead --> Store
    Prefill --> Store
    
    Store --> InitPadding["Initialize Padding<br/>Create noisy_latents_first<br/>(temporal_adaptive_step-1) * window_size"]
    InitPadding --> Ready["Ready for process_input()"]
```

**Reference Fusion: Multi-Modal Feature Extraction**

The reference image undergoes three parallel processing paths: (1) CLIP encoding for semantic features, (2) VAE encoding for latent representation, and (3) conditional image processing for motion encoder input. The Reference UNet pass captures spatial attention features that guide generation. These features are stored differently in standard (attention control) vs TensorRT (prefilled buffers) implementations.

**Sources:** [src/wrapper.py:169-210](), [src/wrapper_trt.py:150-191]()

### Reference Fusion Implementation Differences

| Aspect | Standard (`wrapper.py`) | TensorRT (`wrapper_trt.py`) |
|--------|------------------------|----------------------------|
| Attention Storage | `ReferenceAttentionControl` writer/reader pair | `EngineModel.prefill()` with named buffers |
| Hidden States | `reference_control_reader.update(writer)` | `unet_work.prefill(**{name: hidden_states[name]})` |
| Buffer Names | Managed internally by attention control | 16 explicit names: `d00`, `d01`, ..., `u32` |
| Update Method | `update()` transfers full state | `prefill()` fills specific buffer slots |

**Sources:** [src/wrapper.py:187-194](), [src/wrapper_trt.py:162-180]()

---

## Frame Processing Loop

The `process_input` method is the core inference function, processing driving frames and generating output:

```mermaid
graph TB
    Input["process_input(images)<br/>Tensor (B, C, H, W)"] --> Resize["Fast Resize<br/>F.interpolate to 256x256<br/>Normalize to [0,1]"]
    
    Resize --> FirstCheck{"first_frame?"}
    
    FirstCheck -->|Yes| InterpKPS["Interpolate Keypoints<br/>pose_encoder.interpolate_kps_online<br/>ref → frame1, 13 steps"]
    FirstCheck -->|No| GetKPS["Get Keypoints<br/>pose_encoder.get_kps<br/>(kps_ref, kps_frame1, target)"]
    
    InterpKPS --> DrawKPS["Draw Keypoints<br/>draw_keypoints(mot_bbox_param)<br/>get_boxes(kps_dri)"]
    GetKPS --> DrawKPS
    
    DrawKPS --> CropFaces["Crop Face Patches<br/>crop_face_tensor(image, boxes)<br/>Resize to 224x224"]
    
    CropFaces --> MotionEncode{"first_frame?"}
    
    MotionEncode -->|Yes| MotionInterp["Motion Interpolation<br/>motion_encoder(ref+frame1)<br/>interpolate_tensors(ref, dri, 13)<br/>Initialize motion_bank"]
    MotionEncode -->|No| MotionDirect["Direct Motion Encoding<br/>motion_encoder(face_patches)<br/>Append to motion_pile"]
    
    MotionInterp --> PoseGuide["Pose Guidance<br/>pose_guider(keypoints)"]
    MotionDirect --> PoseGuide
    
    PoseGuide --> PrepareLatents["Prepare Latents<br/>Add noise to ref_image_latents<br/>Concatenate with piles"]
    
    PrepareLatents --> CheckMotionBank{"count > 8?"}
    CheckMotionBank -->|Yes| CalculateDist["Calculate Distance<br/>calculate_dis(motion_bank, motion_out)<br/>threshold=17.0"]
    CheckMotionBank -->|No| Denoise
    
    CalculateDist --> CheckAdd{"distance > threshold<br/>AND num_khf < 3?"}
    CheckAdd -->|Yes| AddKeyframe["Add History Keyframe<br/>Standard: reference_control_reader.update_hkf<br/>TensorRT: unet_work.prefill concatenate"]
    CheckAdd -->|No| Denoise
    
    AddKeyframe --> Denoise["Denoising Process"]
    
    Denoise --> UNetType{"Standard or TensorRT?"}
    
    UNetType -->|Standard| StandardDenoise["Iterative Denoising<br/>4 steps through denoising_unet<br/>scheduler.step() updates latents<br/>Temporal window sliding"]
    UNetType -->|TensorRT| TRTInfer["TensorRT Inference<br/>unet_work(pose, motion, new_noise)<br/>Single fused operation"]
    
    StandardDenoise --> Decode["VAE Decode<br/>vae.decode(latents).sample<br/>Rearrange and normalize"]
    TRTInfer --> Decode
    
    Decode --> UpdateState["Update Internal State<br/>Pop from piles<br/>Increment count<br/>Update motion_bank if needed"]
    
    UpdateState --> Output["Return video frames<br/>NumPy array (F, H, W, C)"]
```

**Frame Processing Loop: Standard vs TensorRT Inference Paths**

The processing loop handles first frame initialization specially, performing keypoint interpolation and motion bank setup. Subsequent frames use cached reference keypoints for efficiency. The motion bank tracks significant motion changes, triggering adaptive keyframe updates when distance exceeds a threshold. The denoising path differs significantly between implementations: standard uses iterative DDIM steps with separate UNet calls, while TensorRT performs a single fused engine inference.

**Sources:** [src/wrapper.py:276-406](), [src/wrapper_trt.py:257-348]()

### First Frame Initialization

The first frame triggers special logic to establish temporal consistency:

```mermaid
graph LR
    subgraph "First Frame Initialization"
        RefImage["Reference Image<br/>ref_cond_tensor"] --> Interpolate["Interpolate KPS<br/>interpolate_kps_online<br/>13 intermediate frames"]
        
        Interpolate --> StoreKPS["Store Reference<br/>kps_ref<br/>kps_frame1"]
        
        RefImage --> RefFace["Crop Reference Face<br/>ref_box from mot_bbox"]
        DrivingFrame["Driving Frame<br/>images[0]"] --> DriFace["Crop Driving Face<br/>boxes[0]"]
        
        RefFace --> MotionEnc["Motion Encoder<br/>[ref, frame1]"]
        DriFace --> MotionEnc
        
        MotionEnc --> RefMotion["ref_motion<br/>[:, :1]"]
        MotionEnc --> DriMotion["dri_motion<br/>[:, 1:]"]
        
        RefMotion --> Interp["Interpolate Tensors<br/>13 steps linear interpolation"]
        DriMotion --> Interp
        
        Interp --> InitPiles["Initialize Piles<br/>motion_pile<br/>pose_pile<br/>latents_pile"]
        
        RefMotion --> InitBank["Initialize motion_bank<br/>ref_motion"]
    end
```

**First Frame Initialization: Keypoint Interpolation and Motion Bank Setup**

The first frame establishes baseline references. The pose encoder generates 13 interpolated keypoint frames between reference and first driving frame, creating smooth motion. The motion encoder processes reference and first frame faces, extracts motion features, and interpolates between them. The reference motion initializes the motion bank for future distance calculations.

**Sources:** [src/wrapper.py:286-343](), [src/wrapper_trt.py:265-305]()

---

## Motion Bank and History Keyframes

The adaptive keyframe system dynamically updates reference features when motion diverges significantly:

```mermaid
graph TB
    subgraph "Motion Bank System"
        NewFrame["New Frame<br/>motion_out from UNet"] --> CheckCount{"count > 8?"}
        
        CheckCount -->|No| Skip["Skip distance check<br/>Continue generation"]
        CheckCount -->|Yes| CalcDist["Calculate Distance<br/>calculate_dis()<br/>motion_bank vs motion_out"]
        
        CalcDist --> Threshold{"min_distance > 17.0?"}
        
        Threshold -->|No| NearBank["Motion similar<br/>No update needed"]
        Threshold -->|Yes| CheckLimit{"num_khf < 3?"}
        
        CheckLimit -->|No| MaxReached["Max keyframes reached<br/>No update"]
        CheckLimit -->|Yes| AddKF["Add History Keyframe"]
        
        AddKF --> ExtractLatent["Extract latent_first<br/>from pred_original_sample"]
        ExtractLatent --> RefUNetPass["Reference UNet Pass<br/>Process new latent"]
        
        RefUNetPass --> UpdateType{"Standard or TensorRT?"}
        
        UpdateType -->|Standard| UpdateHKF["update_hkf()<br/>Concatenate to reader cache"]
        UpdateType -->|TensorRT| ConcatPrefill["Concatenate hidden states<br/>prefill() with updated buffers"]
        
        UpdateHKF --> UpdateBank["Update motion_bank<br/>Concatenate new motion"]
        ConcatPrefill --> UpdateBank
        
        UpdateBank --> IncrKHF["Increment num_khf<br/>Print 'add_keyframes'"]
    end
```

**Motion Bank and History Keyframes: Adaptive Reference Update System**

The motion bank stores reference motion features and compares each new frame against this bank using L2 distance. When the minimum distance exceeds the threshold (17.0) and fewer than 3 history keyframes exist, the system extracts the first latent from the generated video, passes it through the Reference UNet to compute new spatial features, and appends these to the attention cache (standard) or prefilled buffers (TensorRT). This allows the model to maintain quality across diverse motions without reprocessing the original reference.

**Sources:** [src/wrapper.py:349-390](), [src/wrapper_trt.py:325-345]()

### Distance Calculation Implementation

The `calculate_dis` method computes L2 distances between motion features:

```python
# Pseudocode representation of calculate_dis logic
# Sources: src/wrapper.py:253-274, src/wrapper_trt.py:234-255

A_flat = motion_bank.view(num_frames_bank, -1)  # Flatten to (F1, C)
B_flat = motion_out.view(num_frames_new, -1)    # Flatten to (F2, C)

distances = torch.cdist(B_flat, A_flat, p=2)    # Pairwise L2 distances

min_dist, min_idx = distances.min(dim=1)         # Find nearest neighbor

idx_to_add = (min_dist[:1] > threshold).nonzero()  # Check first frame only

if idx_to_add exists:
    motion_bank = torch.cat([motion_bank, motion_out[idx_to_add]], dim=1)
```

**Distance Calculation: Motion Bank Update Logic**

The distance calculation flattens motion tensors, computes pairwise L2 distances, and checks if the minimum distance exceeds the threshold. Only the first frame of the new motion window is checked (`min_dist[:1]`), and if it's sufficiently different, it's added to the motion bank. This prevents redundant keyframes while capturing significant motion variations.

**Sources:** [src/wrapper.py:253-274](), [src/wrapper_trt.py:234-255]()

---

## Standard vs TensorRT Implementation Comparison

The two wrapper implementations differ primarily in their denoising UNet handling:

### Architectural Differences

| Component | Standard (`wrapper.py`) | TensorRT (`wrapper_trt.py`) |
|-----------|------------------------|----------------------------|
| **Denoising UNet** | `UNet3DConditionModel` (PyTorch) | `EngineModel` (TensorRT engine) |
| **Temporal Module** | Loaded separately, merged into UNet | Fused into TensorRT engine |
| **Attention Control** | Separate writer/reader with `update()` | Prefilled buffers with explicit names |
| **Inference Loop** | 4-step DDIM with scheduler | Single engine call with internal scheduling |
| **Latent Management** | Deques with sliding window | Direct concatenation with prefill |
| **History Keyframes** | `update_hkf()` method | Buffer concatenation + prefill |

**Sources:** [src/wrapper.py:70-110](), [src/wrapper_trt.py:96-102]()

### TensorRT-Specific Components

The TensorRT wrapper introduces specialized components for optimized inference:

```mermaid
graph LR
    subgraph "TensorRT Integration"
        Config["tensorrt_target_model<br/>unet_work.engine path"] --> EngineModel["EngineModel<br/>engine_file_path<br/>device_int"]
        
        EngineModel --> Bind["bind()<br/>Map tensor names:<br/>motion_hidden_states_out<br/>pose_cond_fea_out<br/>latents → sample"]
        
        Bind --> Prefill["prefill(**tensors)<br/>Fill input buffers<br/>encoder_hidden_states<br/>reference_hidden_states<br/>latents, motion, pose"]
        
        Prefill --> Infer["__call__()<br/>output_list=['pred_video',<br/>'motion_out', 'latent_first']<br/>return_tensor=True"]
        
        Infer --> Results["TensorRT Results<br/>Dictionary of outputs"]
    end
```

**TensorRT Integration: EngineModel and Buffer Management**

The TensorRT wrapper uses the `EngineModel` class to load and execute the fused engine. The `bind()` method maps human-readable tensor names to engine bindings. The `prefill()` method pre-loads static tensors (encoder hidden states, reference features) into GPU buffers for reuse across frames. The `__call__()` method executes inference with dynamic inputs (pose, motion, new noise) and returns multiple outputs.

**Sources:** [src/wrapper_trt.py:96-102](), [src/wrapper_trt.py:162-180](), [src/wrapper_trt.py:302-320]()

### Performance Characteristics

| Metric | Standard | TensorRT |
|--------|----------|----------|
| **Inference Speed** | Baseline | ~2x faster |
| **Memory Usage** | Higher (separate models) | Lower (fused engine) |
| **Setup Time** | Fast (load .pth files) | Slow (~20 min engine build) |
| **Portability** | Any PyTorch device | Device-specific engines |
| **Flexibility** | Easy to modify | Requires rebuild |

The TensorRT implementation achieves approximately 2x speedup by fusing the denoising UNet, temporal module, and scheduling logic into a single optimized engine. However, this requires device-specific compilation and cannot be transferred between different GPUs.

**Sources:** [src/wrapper.py:1-406](), [src/wrapper_trt.py:1-348]()

---

## State Management and Reset

The `reset()` method clears all internal state, preparing the wrapper for a new sequence:

```mermaid
graph TB
    CallReset["reset()"] --> SetFirst["self.first_frame = True"]
    SetFirst --> ClearBank["self.motion_bank = None"]
    ClearBank --> ResetCount["self.count = 0<br/>self.num_khf = 0"]
    
    ResetCount --> ClearPiles{"Standard or TensorRT?"}
    
    ClearPiles -->|Standard| ClearDeques["Clear deques:<br/>self.latents_pile = deque([])<br/>self.pose_pile = deque([])<br/>self.motion_pile = deque([])"]
    ClearPiles -->|TensorRT| SkipPiles["No piles in TensorRT<br/>(managed by engine)"]
    
    ClearDeques --> ClearWriter["self.reference_control_writer.clear()"]
    SkipPiles --> ClearWriter
    
    ClearWriter --> ClearReader{"Has reader?"}
    ClearReader -->|Standard| ClearReaderYes["self.reference_control_reader.clear()"]
    ClearReader -->|TensorRT| ClearReaderNo["No reader in TensorRT"]
    
    ClearReaderYes --> Ready["Ready for new fuse_reference()"]
    ClearReaderNo --> Ready
```

**State Reset: Preparing for New Sequence**

The reset method returns the wrapper to its initial state. The `first_frame` flag is set to trigger initialization logic, the motion bank is cleared, counters are zeroed, and temporal piles (standard only) are emptied. Attention control modules are cleared to release cached features. After reset, `fuse_reference()` must be called before `process_input()`.

**Sources:** [src/wrapper.py:145-154](), [src/wrapper_trt.py:131-136]()

### Internal State Variables

| Variable | Type | Purpose |
|----------|------|---------|
| `first_frame` | `bool` | Triggers first frame initialization logic |
| `motion_bank` | `torch.Tensor \| None` | Reference motion features for distance calculation |
| `count` | `int` | Frame counter, triggers distance checking after 8 frames |
| `num_khf` | `int` | Number of history keyframes added (max 3) |
| `latents_pile` | `deque` | Sliding window of latent tensors (standard only) |
| `pose_pile` | `deque` | Sliding window of pose features (standard only) |
| `motion_pile` | `deque` | Sliding window of motion features (standard only) |
| `kps_ref` | `torch.Tensor` | Reference keypoints from first frame |
| `kps_frame1` | `torch.Tensor` | First driving frame keypoints |
| `encoder_hidden_states` | `torch.Tensor` | CLIP embeddings from reference image |
| `ref_image_latents` | `torch.Tensor` | VAE-encoded reference latents |

**Sources:** [src/wrapper.py:145-154](), [src/wrapper_trt.py:131-136]()

---

## Memory Optimization Features

Both wrappers support memory optimization techniques to reduce VRAM usage:

### XFormers Integration

The `enable_xformers_memory_efficient_attention()` method enables memory-efficient attention:

```python
# Standard implementation
def enable_xformers_memory_efficient_attention(self):
    self.reference_unet.enable_xformers_memory_efficient_attention()
    self.denoising_unet.enable_xformers_memory_efficient_attention()

# TensorRT implementation  
def enable_xformers_memory_efficient_attention(self):
    self.reference_unet.enable_xformers_memory_efficient_attention()
    # Denoising UNet is fused in engine, doesn't support xformers
```

**Sources:** [src/wrapper.py:156-158](), [src/wrapper_trt.py:138-139]()

XFormers is automatically enabled during initialization if available. In the standard wrapper, it applies to both UNets. In the TensorRT wrapper, it only applies to the Reference UNet since the denoising operations are handled by the fused engine.

### Fast Resize Optimization

The `fast_resize()` method uses PyTorch's optimized bilinear interpolation:

```python
def fast_resize(self, images, target_width, target_height) -> torch.Tensor:
    tgt_cond_tensor = F.interpolate(
        images,
        size=(target_width, target_height),
        mode="bilinear",
        align_corners=False,
    )
    return tgt_cond_tensor
```

**Sources:** [src/wrapper.py:160-167](), [src/wrapper_trt.py:141-148]()

This method avoids PIL-based resizing and leverages GPU-accelerated interpolation, significantly faster than CPU-based image processing for real-time applications.

---

## Summary

The PersonaLive wrapper classes provide a unified interface for portrait animation inference, abstracting the complexity of multi-model coordination, temporal processing, and adaptive keyframe management. The standard implementation offers flexibility and ease of use with pure PyTorch, while the TensorRT implementation delivers approximately 2x speedup through fused engine optimization. Both implementations maintain the same external interface, allowing seamless switching based on performance requirements and hardware capabilities.

**Sources:** [src/wrapper.py:1-406](), [src/wrapper_trt.py:1-348]()

---

# Page: Multiprocessing Architecture

# Multiprocessing Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_online.py
- webcam/vid2vid.py

</details>



## Purpose and Scope

This document explains the multiprocessing architecture used in PersonaLive for isolating inference computation from user interaction handling. The system employs a process-based separation model with queue-based inter-process communication (IPC) and event-based synchronization to achieve non-blocking real-time performance.

For the higher-level pipeline structure, see [Video-to-Video Pipeline](#6.1). For model wrapper implementations that run within the worker process, see [PersonaLive Wrappers](#6.2). For web server architecture and connection management, see [Backend Architecture](#5.1).

---

## Process Separation Model

PersonaLive separates concerns using a dual-process architecture where the main process handles user interaction (FastAPI server, WebSocket connections) while a separate daemon process performs GPU-intensive inference.

### Architecture Diagram

```mermaid
graph TB
    subgraph MainProcess["Main Process (Python)"]
        FastAPI["FastAPI Server"]
        ConnectionManager["ConnectionManager"]
        PredictionLoop["prediction_loop thread"]
    end
    
    subgraph WorkerProcess["Worker Process (Daemon)"]
        GenerateProcess["generate_process function"]
        PersonaLiveWrapper["PersonaLive wrapper"]
        ModelComponents["VAE + UNet + Motion + Pose"]
    end
    
    subgraph IPCMechanisms["Inter-Process Communication"]
        InputQueue["input_queue (Queue)"]
        OutputQueue["output_queue (Queue)"]
        ReferenceQueue["reference_queue (Queue)"]
        PrepareEvent["prepare_event (Event)"]
        StopEvent["stop_event (Event)"]
        RestartEvent["restart_event (Event)"]
        ResetEvent["reset_event (Event)"]
    end
    
    FastAPI --> ConnectionManager
    ConnectionManager --> PredictionLoop
    PredictionLoop --> InputQueue
    OutputQueue --> PredictionLoop
    
    InputQueue --> GenerateProcess
    ReferenceQueue --> GenerateProcess
    GenerateProcess --> OutputQueue
    GenerateProcess --> PersonaLiveWrapper
    PersonaLiveWrapper --> ModelComponents
    
    PrepareEvent -.->|signals ready| FastAPI
    StopEvent -.->|signals shutdown| GenerateProcess
    RestartEvent -.->|signals restart| GenerateProcess
    ResetEvent -.->|signals reset| GenerateProcess
```

**Sources:** [webcam/vid2vid.py:50-72](), [inference_online.py:33-43]()

### Process Creation

The worker process is spawned during pipeline initialization using Python's `multiprocessing.Process` with the `daemon=True` flag, ensuring it terminates when the main process exits.

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Worker as Worker Process
    participant Event as prepare_event
    
    Main->>Worker: Process(target=generate_process, daemon=True)
    Main->>Worker: process.start()
    Worker->>Worker: Initialize PersonaLive wrapper
    Worker->>Worker: Load models to GPU
    Worker->>Event: prepare_event.set()
    Event-->>Main: Signal ready
    Main->>Main: Continue initialization
```

**Sources:** [webcam/vid2vid.py:65-72]()

| Component | Location | Responsibility |
|-----------|----------|----------------|
| Main Process | [inference_online.py:288-329]() | FastAPI server, WebSocket management, HTTP endpoints |
| Worker Process | [webcam/vid2vid.py:119-160]() | Model inference, GPU operations, frame generation |
| Process Spawn | [webcam/vid2vid.py:65-70]() | Creates daemon process with `generate_process` target |
| Start Method | [inference_online.py:292]() | Sets `spawn` method for multiprocessing |

---

## Queue-Based Communication

The system uses three `multiprocessing.Queue` objects for unidirectional data flow between processes. Queues provide thread-safe, process-safe FIFO communication without requiring explicit synchronization.

### Queue Data Flow

```mermaid
graph LR
    subgraph Main["Main Process"]
        WebSocket["WebSocket Handler"]
        ProduceLoop["produce_outputs()"]
        FuseRef["fuse_reference()"]
    end
    
    subgraph Queues["IPC Queues"]
        IQ["input_queue"]
        OQ["output_queue"]
        RQ["reference_queue"]
    end
    
    subgraph Worker["Worker Process"]
        ReadImages["read_images_from_queue()"]
        ProcessInput["pipeline.process_input()"]
        PutOutput["output_queue.put()"]
    end
    
    WebSocket -->|"driving frames (tensor)"| IQ
    FuseRef -->|"reference image (PIL)"| RQ
    
    IQ -->|"batch tensors"| ReadImages
    RQ -->|"PIL.Image"| ProcessInput
    
    ReadImages --> ProcessInput
    ProcessInput --> PutOutput
    PutOutput --> OQ
    
    OQ -->|"numpy arrays"| ProduceLoop
    ProduceLoop -->|"PIL.Image list"| WebSocket
```

**Sources:** [webcam/vid2vid.py:56-59](), [webcam/vid2vid.py:78-100]()

### Queue Specifications

| Queue | Direction | Data Type | Purpose | Producer | Consumer |
|-------|-----------|-----------|---------|----------|----------|
| `input_queue` | Main → Worker | `torch.Tensor` (B, C, H, W) | Driving frames from webcam | [webcam/vid2vid.py:78-83]() | [webcam/vid2vid.py:144]() |
| `output_queue` | Worker → Main | `numpy.ndarray` (H, W, C) | Generated animation frames | [webcam/vid2vid.py:159-160]() | [webcam/vid2vid.py:92-101]() |
| `reference_queue` | Main → Worker | `PIL.Image` | Reference portrait for fusion | [webcam/vid2vid.py:89-90]() | [webcam/vid2vid.py:135-136]() |

**Sources:** [webcam/vid2vid.py:56-59](), [webcam/vid2vid.py:119-160]()

### Queue Operations

The system uses blocking and non-blocking queue operations depending on the context:

**Blocking Operations:**
- `reference_queue.get()` - Blocks until reference image is uploaded [webcam/vid2vid.py:135]()
- `input_queue` via `read_images_from_queue()` - Blocks until `chunk_size` frames available [webcam/vid2vid.py:144]()

**Non-blocking Operations:**
- `output_queue.get_nowait()` - Returns immediately with `queue.Empty` exception if empty [webcam/vid2vid.py:96]()
- `input_queue.put()` - Adds driving frame without blocking [webcam/vid2vid.py:83]()

### Queue Clearing

The system implements queue clearing for state management:

```mermaid
sequenceDiagram
    participant User as User Action
    participant Main as Main Process
    participant Event as Event Signal
    participant Worker as Worker Process
    participant Queue as input_queue
    
    User->>Main: Pause/Restart request
    Main->>Event: restart_event.set()
    Main->>Queue: clear_queue(output_queue)
    Worker->>Event: Check restart_event.is_set()
    Worker->>Queue: clear_queue(input_queue)
    Worker->>Event: restart_event.clear()
```

**Sources:** [webcam/vid2vid.py:85-87](), [webcam/vid2vid.py:140-142]()

---

## Event Synchronization

The system uses `multiprocessing.Event` objects for coordination between processes. Events provide a simple boolean flag with wait/set/clear semantics that work across process boundaries.

### Event Coordination Model

```mermaid
stateDiagram-v2
    [*] --> Initializing: Process.start()
    Initializing --> Ready: prepare_event.set()
    Ready --> Processing: reference_queue.get()
    Processing --> Processing: Normal operation
    Processing --> Restarting: restart_event.set()
    Processing --> Resetting: reset_event.set()
    Processing --> Shutdown: stop_event.set()
    Restarting --> Processing: clear queues
    Resetting --> Ready: clear state, wait for reference
    Shutdown --> [*]: process.join()
```

**Sources:** [webcam/vid2vid.py:60-63](), [webcam/vid2vid.py:119-160]()

### Event Reference Table

| Event | Purpose | Set By | Checked By | Behavior |
|-------|---------|--------|------------|----------|
| `prepare_event` | Signal worker ready | Worker [webcam/vid2vid.py:133]() | Main [webcam/vid2vid.py:72]() | Main blocks until worker initializes |
| `stop_event` | Trigger graceful shutdown | Main [webcam/vid2vid.py:105]() | Worker [webcam/vid2vid.py:139]() | Worker exits generation loop |
| `restart_event` | Clear input buffer | Main [webcam/vid2vid.py:86]() | Worker [webcam/vid2vid.py:140-142]() | Worker clears `input_queue` |
| `reset_event` | Reset pipeline state | Main [webcam/vid2vid.py:75]() | Worker [webcam/vid2vid.py:145-154]() | Worker resets model, waits for new reference |

**Sources:** [webcam/vid2vid.py:60-63](), [webcam/vid2vid.py:119-160]()

### Event Usage Pattern

Events follow a consistent pattern:

1. **Set**: Signal from producer (usually main process)
2. **Check**: Polling by consumer (usually worker process)
3. **Clear**: Reset flag after handling
4. **Action**: Execute associated behavior

Example from restart flow:

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant RestartEvent as restart_event
    participant Worker as Worker Process
    participant InputQ as input_queue
    
    Main->>RestartEvent: restart_event.set()
    Main->>Main: clear_queue(output_queue)
    
    loop Worker Generation Loop
        Worker->>RestartEvent: if restart_event.is_set()
        RestartEvent-->>Worker: True
        Worker->>InputQ: clear_queue(input_queue)
        Worker->>RestartEvent: restart_event.clear()
    end
```

**Sources:** [webcam/vid2vid.py:85-87](), [webcam/vid2vid.py:140-142]()

---

## Threading Layer

In addition to multiprocessing, the online inference mode adds a threading layer within the main process for asynchronous prediction handling.

### Thread Architecture

```mermaid
graph TB
    subgraph MainProcess["Main Process"]
        subgraph AsyncIOEventLoop["AsyncIO Event Loop"]
            WebSocketHandler["WebSocket Handler (async)"]
            PushResults["push_results_to_client (async)"]
        end
        
        subgraph ThreadPool["Thread Pool"]
            PredictionThread["prediction_loop (thread)"]
        end
        
        subgraph ProcessWorker["generate_process"]
            InferenceLogic["Inference Logic"]
        end
    end
    
    WebSocketHandler -->|"asyncio.create_task"| PushResults
    WebSocketHandler -->|"asyncio.to_thread"| PredictionThread
    
    PredictionThread -->|"pipeline.produce_outputs()"| ProcessWorker
    ProcessWorker -->|"frames via queue"| PredictionThread
    PredictionThread -->|"asyncio.run_coroutine_threadsafe"| PushResults
    PushResults -->|"websocket.send_bytes"| Client["Browser Client"]
```

**Sources:** [inference_online.py:172-190](), [inference_online.py:120-170]()

### Threading Components

| Component | Type | Purpose | Location |
|-----------|------|---------|----------|
| `prediction_loop` | Thread Function | Pull outputs from worker process | [inference_online.py:175-186]() |
| `push_results_to_client` | Async Coroutine | Send frames to WebSocket client | [inference_online.py:120-170]() |
| `handle_websocket_input` | Async Coroutine | Receive frames from WebSocket client | [inference_online.py:84-118]() |
| `produce_predictions_task` | AsyncIO Task | Wrapper for thread execution | [inference_online.py:188-190]() |
| `produce_predictions_stop_event` | Threading Event | Signal thread shutdown | [inference_online.py:173]() |

**Sources:** [inference_online.py:39-41](), [inference_online.py:172-190]()

### Thread Coordination

The threading layer coordinates between AsyncIO coroutines and the worker process:

```mermaid
sequenceDiagram
    participant WS as WebSocket Handler
    participant Loop as AsyncIO Loop
    participant Thread as prediction_loop Thread
    participant Worker as Worker Process
    participant Queue as output_queue
    
    WS->>Loop: create_task(push_results_to_client)
    WS->>Thread: asyncio.to_thread(prediction_loop)
    
    loop Continuous Generation
        Thread->>Worker: pipeline.produce_outputs()
        Worker->>Queue: put generated frames
        Queue-->>Worker: frames available
        Worker-->>Thread: List[PIL.Image]
        Thread->>Thread: map(pil_to_frame, images)
        Thread->>Loop: run_coroutine_threadsafe(put_frames)
        Loop->>WS: frames available in user queue
    end
```

**Sources:** [inference_online.py:175-186]()

---

## Graceful Shutdown Mechanisms

The system implements multiple layers of shutdown coordination to ensure clean termination of all processes and threads.

### Shutdown Coordination Flow

```mermaid
graph TB
    subgraph Triggers["Shutdown Triggers"]
        SIGINT["SIGINT (Ctrl+C)"]
        SIGTERM["SIGTERM"]
        WSDisconnect["WebSocket Disconnect"]
        AppShutdown["FastAPI Shutdown Event"]
    end
    
    subgraph MainCleanup["Main Process Cleanup"]
        SignalHandler["signal_handler()"]
        AppCleanup["app.cleanup()"]
        StopThread["Stop prediction thread"]
        DisconnectAll["conn_manager.disconnect_all()"]
    end
    
    subgraph WorkerCleanup["Worker Process Cleanup"]
        SetStopEvent["stop_event.set()"]
        ExitLoop["Exit generation loop"]
        ProcessJoin["process.join(timeout)"]
        ProcessTerminate["process.terminate()"]
        ProcessKill["process.kill()"]
    end
    
    SIGINT --> SignalHandler
    SIGTERM --> SignalHandler
    WSDisconnect --> AppCleanup
    AppShutdown --> AppCleanup
    
    SignalHandler --> AppCleanup
    
    AppCleanup --> StopThread
    AppCleanup --> DisconnectAll
    DisconnectAll --> SetStopEvent
    
    SetStopEvent --> ExitLoop
    ExitLoop --> ProcessJoin
    ProcessJoin -->|"timeout expired"| ProcessTerminate
    ProcessTerminate -->|"still alive"| ProcessKill
```

**Sources:** [inference_online.py:240-263](), [inference_online.py:267-285](), [webcam/vid2vid.py:103-117]()

### Shutdown Sequence

The shutdown follows a cascading sequence with multiple fallback mechanisms:

#### 1. Signal Handling

The main process registers signal handlers for `SIGINT` and `SIGTERM`:

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant Signal as Signal Handler
    participant Cleanup as Cleanup Thread
    participant App as App Instance
    participant Loop as Event Loop
    
    OS->>Signal: SIGINT/SIGTERM
    Signal->>Cleanup: Create cleanup thread
    Cleanup->>Loop: Create new event loop
    Cleanup->>App: app_instance.cleanup()
    App->>App: Disconnect all users
    App->>App: Stop prediction thread
    Cleanup->>Loop: Close event loop
    Signal->>OS: sys.exit(0)
```

**Sources:** [inference_online.py:267-285](), [inference_online.py:290-291]()

#### 2. Thread Termination

The prediction thread is stopped using a threading event:

| Step | Action | Location |
|------|--------|----------|
| 1. Set stop event | `produce_predictions_stop_event.set()` | [inference_online.py:248-249]() |
| 2. Cancel task | `produce_predictions_task.cancel()` | [inference_online.py:252]() |
| 3. Await completion | `await produce_predictions_task` | [inference_online.py:254]() |
| 4. Handle cancellation | `except asyncio.CancelledError` | [inference_online.py:255-256]() |

**Sources:** [inference_online.py:244-256]()

#### 3. Worker Process Termination

Worker processes are terminated using a graduated approach:

```python
# Pseudo-code representation of the termination logic
1. stop_event.set()           # Signal graceful shutdown
2. process.join(timeout=1.0)  # Wait up to 1 second
3. process.terminate()        # Send SIGTERM if still alive
4. process.join(timeout=0.5)  # Wait up to 0.5 seconds
5. process.kill()             # Force kill if necessary
```

**Sources:** [webcam/vid2vid.py:103-117]()

### Cleanup Order

The cleanup follows a specific order to prevent resource leaks:

1. **Stop accepting new work** - Set stop/shutdown events
2. **Drain queues** - Process or clear remaining items
3. **Terminate threads** - Cancel AsyncIO tasks
4. **Disconnect clients** - Close WebSocket connections
5. **Terminate worker processes** - Graceful → SIGTERM → SIGKILL
6. **Release resources** - Close queues, release GPU memory

**Sources:** [inference_online.py:244-263](), [webcam/vid2vid.py:103-117]()

---

## Lifecycle Management

The complete lifecycle of the multiprocessing system from initialization to shutdown:

### Complete Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Init: Pipeline.__init__()
    
    Init --> ProcessSpawn: Create worker process
    ProcessSpawn --> WorkerInit: generate_process starts
    WorkerInit --> LoadModels: Load PersonaLive
    LoadModels --> SignalReady: prepare_event.set()
    SignalReady --> WaitReference: Block on reference_queue
    
    WaitReference --> Ready: Reference uploaded
    Ready --> Idle: Waiting for input
    
    Idle --> Processing: Frames in input_queue
    Processing --> Generating: pipeline.process_input()
    Generating --> OutputFrames: Put to output_queue
    OutputFrames --> Idle: Continue loop
    
    Idle --> Restarting: restart_event set
    Processing --> Restarting
    Restarting --> Idle: Clear queues
    
    Idle --> Resetting: reset_event set
    Processing --> Resetting
    Resetting --> WaitReference: Clear state
    
    Idle --> Shutdown: stop_event set
    Processing --> Shutdown
    Shutdown --> Cleanup: Exit loop
    Cleanup --> [*]: Process terminated
```

**Sources:** [webcam/vid2vid.py:50-72](), [webcam/vid2vid.py:119-160]()

### State Transitions

| From State | To State | Trigger | Action |
|------------|----------|---------|--------|
| Init | WorkerInit | `process.start()` | Spawn daemon process |
| WorkerInit | SignalReady | Models loaded | `prepare_event.set()` |
| SignalReady | WaitReference | Automatic | Block on `reference_queue.get()` |
| WaitReference | Ready | Reference upload | `pipeline.fuse_reference()` |
| Ready/Idle | Processing | Frames available | Read from `input_queue` |
| Processing | OutputFrames | Generation complete | Put to `output_queue` |
| Any | Restarting | User pause/resume | Clear input queue |
| Any | Resetting | User reset | Clear state, wait for new reference |
| Any | Shutdown | Server stop | Exit generation loop |

**Sources:** [webcam/vid2vid.py:119-160]()

### Resource Management

The system manages resources across process boundaries:

| Resource | Lifetime | Owner | Cleanup Method |
|----------|----------|-------|----------------|
| GPU Memory | Worker process lifetime | PersonaLive wrapper | Automatic on process exit |
| Queue Objects | Pipeline lifetime | Main process | Garbage collected |
| Event Objects | Pipeline lifetime | Main process | Garbage collected |
| Worker Process | Pipeline lifetime | Main process | [webcam/vid2vid.py:103-117]() |
| Thread Objects | Connection lifetime | Main process | Task cancellation [inference_online.py:252]() |
| WebSocket Connections | User session lifetime | ConnectionManager | [inference_online.py:78]() |

**Sources:** [webcam/vid2vid.py:103-117](), [inference_online.py:244-263]()

---

## Process Isolation Benefits

The multiprocessing architecture provides several key benefits:

### Isolation Properties

| Property | Benefit | Implementation |
|----------|---------|----------------|
| **Memory Isolation** | GPU OOM in worker doesn't crash server | Separate process address space |
| **GIL Avoidance** | True parallel execution | Process-based parallelism [inference_online.py:292]() |
| **Fault Tolerance** | Worker crash can be recovered | Daemon process with supervision |
| **Resource Control** | Easy to monitor/limit GPU usage | Process-level resource tracking |
| **Clean Shutdown** | Terminate worker without cleanup | SIGKILL as fallback [webcam/vid2vid.py:116]() |

**Sources:** [webcam/vid2vid.py:65-70](), [inference_online.py:292]()

### Performance Characteristics

The architecture achieves non-blocking behavior through:

- **Asynchronous I/O**: WebSocket handling in AsyncIO
- **Queue Buffering**: Decouples production from consumption
- **Thread Polling**: `prediction_loop` continuously pulls results
- **Process Isolation**: Worker runs at full GPU utilization

**Sources:** [inference_online.py:172-190](), [webcam/vid2vid.py:92-101]()

---

**Related Pages:**
- [Video-to-Video Pipeline](#6.1) - Higher-level pipeline structure
- [PersonaLive Wrappers](#6.2) - Model wrapper implementations
- [Backend Architecture](#5.1) - FastAPI server design
- [Real-time Communication](#5.3) - WebSocket protocol details

---

# Page: Configuration

# Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py

</details>



This page provides an overview of PersonaLive's configuration system, including how configuration files are organized, loaded, and used throughout the system. The configuration system uses OmegaConf to manage YAML-based settings for both offline and online inference modes.

For detailed information on specific configuration parameters and their values, see [Parameter Reference](#7.2). For guidance on how configuration settings affect specific inference modes, see [Offline Inference](#4.1) and [Online Inference](#4.2).

---

## Configuration Architecture

PersonaLive uses a hierarchical configuration system built on OmegaConf, which provides YAML-based configuration files with support for variable interpolation and structured access. The system separates concerns into multiple configuration layers:

```mermaid
graph TB
    subgraph "Configuration Files"
        OfflineYAML["configs/prompts/<br/>personalive_offline.yaml"]
        OnlineYAML["configs/prompts/<br/>personalive_online.yaml"]
        InferenceYAML["Inference Config<br/>(referenced by main config)"]
    end
    
    subgraph "Command-Line Arguments"
        OfflineCLI["inference_offline.py<br/>--config --seed -L<br/>--use_xformers --stream_gen<br/>--reference_image --driving_video"]
        OnlineCLI["inference_online.py<br/>--config --port<br/>--acceleration"]
    end
    
    subgraph "Configuration Loading"
        OmegaConf["OmegaConf.load()"]
        Merge["Merge with CLI args"]
    end
    
    subgraph "Runtime Configuration"
        ModelPaths["Model Weight Paths<br/>vae_path, denoising_unet_path, etc."]
        InferParams["Inference Parameters<br/>num_inference_steps<br/>guidance_scale, etc."]
        PipelineSettings["Pipeline Settings<br/>temporal_window_size<br/>temporal_adaptive_step"]
        HardwareOpts["Hardware Options<br/>weight_dtype, device<br/>use_xformers, acceleration"]
    end
    
    OfflineYAML --> OmegaConf
    OnlineYAML --> OmegaConf
    OfflineCLI --> Merge
    OnlineCLI --> Merge
    OmegaConf --> Merge
    
    Merge --> ModelPaths
    Merge --> InferParams
    Merge --> PipelineSettings
    Merge --> HardwareOpts
    
    InferenceYAML -.referenced by.-> OfflineYAML
    InferenceYAML -.referenced by.-> OnlineYAML
```

**Sources:** [inference_offline.py:29-49](), [README.md:96-113]()

---

## Configuration File Structure

### Main Configuration Files

The system provides two primary configuration entry points corresponding to the two inference modes:

| Configuration File | Purpose | Entry Point Script |
|-------------------|---------|-------------------|
| `configs/prompts/personalive_offline.yaml` | Batch video generation settings | `inference_offline.py` |
| `configs/prompts/personalive_online.yaml` | Real-time streaming settings | `inference_online.py` |

Both configuration files share a common structure but contain mode-specific defaults optimized for their use cases.

### Configuration File Components

```mermaid
graph LR
    subgraph "Main Config YAML"
        WeightPaths["Weight Paths<br/>pretrained_base_model_path<br/>vae_path<br/>denoising_unet_path<br/>motion_encoder_path<br/>pose_guider_path<br/>reference_unet_path<br/>temporal_module_path<br/>motion_extractor_path<br/>image_encoder_path"]
        
        InferRef["inference_config:<br/>path to inference YAML"]
        
        DataType["weight_dtype: fp16/fp32"]
        
        TestCases["test_cases:<br/>reference_image: [driving_videos]"]
    end
    
    subgraph "Inference Config YAML"
        UNetKwargs["unet_additional_kwargs:<br/>use_motion_module: true<br/>motion_module_kwargs"]
        
        NoiseScheduler["noise_scheduler_kwargs:<br/>num_train_timesteps: 1000<br/>beta_schedule: linear<br/>steps_offset: 1"]
    end
    
    InferRef -.loads.-> UNetKwargs
    InferRef -.loads.-> NoiseScheduler
```

**Sources:** [inference_offline.py:49-60]()

---

## Configuration Loading Mechanism

### Loading Sequence

PersonaLive loads configurations in a two-stage process:

```mermaid
sequenceDiagram
    participant Script as inference_offline.py<br/>or inference_online.py
    participant ArgParser as argparse.ArgumentParser
    participant OmegaConf as OmegaConf
    participant MainConfig as Main YAML Config
    participant InferConfig as Inference Config
    
    Script->>ArgParser: parse_args()
    ArgParser-->>Script: args (with defaults)
    
    Script->>OmegaConf: OmegaConf.load(args.config)
    OmegaConf->>MainConfig: Load YAML
    MainConfig-->>OmegaConf: config object
    OmegaConf-->>Script: config
    
    Script->>OmegaConf: OmegaConf.load(config.inference_config)
    OmegaConf->>InferConfig: Load referenced YAML
    InferConfig-->>OmegaConf: infer_config object
    OmegaConf-->>Script: infer_config
    
    Note over Script: Merge command-line args<br/>with config values<br/>(CLI args take precedence)
```

**Sources:** [inference_offline.py:29-60]()

### Configuration Loading Code Pattern

The typical configuration loading pattern used in PersonaLive:

[inference_offline.py:29-60]()
```python
# Parse command-line arguments (with defaults)
parser = argparse.ArgumentParser()
parser.add_argument("--config", type=str, default='configs/prompts/personalive_offline.yaml')
# ... other arguments
args = parser.parse_args()

# Load main configuration file
config = OmegaConf.load(args.config)

# Extract weight_dtype setting
if config.weight_dtype == "fp16":
    weight_dtype = torch.float16
else:
    weight_dtype = torch.float32

# Load inference-specific configuration
infer_config = OmegaConf.load(config.inference_config)
```

**Sources:** [inference_offline.py:29-60]()

---

## Command-Line Override System

Command-line arguments provide runtime overrides for configuration values, allowing users to customize behavior without modifying YAML files.

### Offline Inference Overrides

```mermaid
graph LR
    subgraph "Command-Line Arguments"
        ConfigArg["--config<br/>Default: personalive_offline.yaml"]
        LArg["-L<br/>Max frames to generate"]
        SeedArg["--seed<br/>Random seed"]
        XformersArg["--use_xformers<br/>Enable xFormers"]
        StreamArg["--stream_gen<br/>Enable streaming strategy"]
        RefImgArg["--reference_image<br/>Override reference image"]
        DriVidArg["--driving_video<br/>Override driving video"]
    end
    
    subgraph "Configuration Values"
        ConfigFile["Main config YAML"]
        VideoLength["video_length"]
        RandomSeed["generator seed"]
        MemoryOpt["Memory optimization"]
        GenStrategy["Generation strategy"]
        TestCases["test_cases from config"]
    end
    
    ConfigArg --> ConfigFile
    LArg --> VideoLength
    SeedArg --> RandomSeed
    XformersArg --> MemoryOpt
    StreamArg --> GenStrategy
    RefImgArg -.overrides.-> TestCases
    DriVidArg -.overrides.-> TestCases
```

**Offline Command-Line Arguments:**

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | str | `configs/prompts/personalive_offline.yaml` | Path to configuration YAML file |
| `--name` | str | `personalive_offline` | Name for output directory |
| `-W` | int | 512 | Output video width |
| `-H` | int | 512 | Output video height |
| `-L` | int | 100 | Maximum number of frames to generate |
| `--seed` | int | 42 | Random seed for reproducibility |
| `--device` | str | `cuda` | Device for inference |
| `--use_xformers` | bool | True | Enable xFormers memory-efficient attention |
| `--stream_gen` | bool | True | Use streaming generation strategy (reduces VRAM) |
| `--reference_image` | str | '' | Path to reference image (overrides config) |
| `--driving_video` | str | '' | Path to driving video (overrides config) |

**Sources:** [inference_offline.py:29-44](), [README.md:96-113]()

### Online Inference Overrides

```mermaid
graph LR
    subgraph "Command-Line Arguments"
        OnlineConfig["--config<br/>Default: personalive_online.yaml"]
        AccelArg["--acceleration<br/>none/xformers/tensorrt"]
        PortArg["--port<br/>Server port"]
    end
    
    subgraph "Configuration & Runtime"
        OnlineYAML["Online config YAML"]
        AccelMode["Acceleration mode:<br/>Standard PyTorch<br/>xFormers attention<br/>TensorRT engines"]
        ServerPort["FastAPI server port"]
    end
    
    OnlineConfig --> OnlineYAML
    AccelArg --> AccelMode
    PortArg --> ServerPort
```

**Online Command-Line Arguments:**

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--config` | str | `configs/prompts/personalive_online.yaml` | Path to configuration YAML file |
| `--port` | int | 7860 | Port for FastAPI server |
| `--acceleration` | str | `xformers` | Acceleration mode: `none`, `xformers`, or `tensorrt` |

**Sources:** [README.md:149-152]()

### Override Priority

Configuration values are resolved in the following priority order (highest to lowest):

1. **Command-line arguments** - Explicitly provided CLI args
2. **Main configuration file** - Values in the loaded YAML file
3. **Hardcoded defaults** - Defaults defined in argparse

The override implementation in code:

[inference_offline.py:174-177]()
```python
if args.reference_image and args.driving_video:
    # Command-line args override test_cases from config
    args.test_cases = {args.reference_image: [args.driving_video]}
else:
    # Use test_cases from config file
    args.test_cases = OmegaConf.load(args.config)["test_cases"]
```

**Sources:** [inference_offline.py:174-177]()

---

## Configuration Usage in Pipelines

### Model Component Initialization

Configuration values are used to initialize model components throughout the system:

```mermaid
graph TB
    subgraph "Configuration Values"
        Config["config object<br/>from OmegaConf"]
        InferConfig["infer_config object<br/>from referenced YAML"]
    end
    
    subgraph "Model Paths from Config"
        VAEPath["config.vae_path"]
        UNetPath["config.pretrained_base_model_path"]
        DenoisingPath["config.denoising_unet_path"]
        MotionEncPath["config.motion_encoder_path"]
        PoseGuiderPath["config.pose_guider_path"]
        ImageEncPath["config.image_encoder_path"]
    end
    
    subgraph "Model Initialization"
        VAE["AutoencoderKL.from_pretrained()"]
        RefUNet["UNet2DConditionModel.from_pretrained()"]
        DenUNet["UNet3DConditionModel.from_pretrained_2d()"]
        MotionEnc["MotEncoder()"]
        PoseGuide["PoseGuider()"]
        ImageEnc["CLIPVisionModelWithProjection.from_pretrained()"]
    end
    
    subgraph "Additional Kwargs"
        UNetKwargs["infer_config.unet_additional_kwargs"]
        SchedulerKwargs["infer_config.noise_scheduler_kwargs"]
    end
    
    Config --> VAEPath
    Config --> UNetPath
    Config --> DenoisingPath
    Config --> MotionEncPath
    Config --> PoseGuiderPath
    Config --> ImageEncPath
    
    VAEPath --> VAE
    UNetPath --> RefUNet
    DenoisingPath --> DenUNet
    MotionEncPath --> MotionEnc
    PoseGuiderPath --> PoseGuide
    ImageEncPath --> ImageEnc
    
    InferConfig --> UNetKwargs
    InferConfig --> SchedulerKwargs
    
    UNetKwargs --> DenUNet
    SchedulerKwargs --> DenUNet
```

**Sources:** [inference_offline.py:56-126]()

### Pipeline Configuration Usage

The pipeline uses configuration values to control generation behavior:

[inference_offline.py:237-250]()
```python
gen_video = pipe(
    ori_pose_images,
    ref_image_pil,
    dri_faces,
    ref_face_pil,
    width,                              # from args
    height,                             # from args
    len(dri_faces),                     # video_length
    num_inference_steps=4,              # hardcoded for 4-step DDIM
    guidance_scale=1.0,                 # classifier-free guidance disabled
    generator=generator,                # from args.seed
    temporal_window_size = 4,           # hardcoded sliding window
    temporal_adaptive_step = 4,         # hardcoded adaptive step
)
```

**Sources:** [inference_offline.py:237-250]()

### Scheduler Configuration

The DDIM scheduler is configured using values from the inference config:

[inference_offline.py:80-83]()
```python
sched_kwargs = OmegaConf.to_container(
    OmegaConf.load(config.inference_config).noise_scheduler_kwargs
)
scheduler = DDIMScheduler(**sched_kwargs)
```

**Sources:** [inference_offline.py:80-83]()

---

## Configuration Categories

### Model Weight Paths

These configuration keys specify locations of pretrained model weights:

| Configuration Key | Purpose | Typical Value |
|------------------|---------|---------------|
| `pretrained_base_model_path` | Base Stable Diffusion model | `pretrained_weights/sd-image-variations-diffusers` |
| `vae_path` | VAE model path | `pretrained_weights/sd-vae-ft-mse` |
| `denoising_unet_path` | Denoising UNet weights | `pretrained_weights/personalive/denoising_unet.pth` |
| `reference_unet_path` | Reference UNet weights (derived from denoising path) | Computed as `denoising_unet_path.replace('denoising_unet', 'reference_unet')` |
| `motion_encoder_path` | Motion encoder weights (derived) | Computed as `denoising_unet_path.replace('denoising_unet', 'motion_encoder')` |
| `pose_guider_path` | Pose guider weights (derived) | Computed as `denoising_unet_path.replace('denoising_unet', 'pose_guider')` |
| `temporal_module_path` | Temporal module weights (derived) | Computed as `denoising_unet_path.replace('denoising_unet', 'temporal_module')` |
| `motion_extractor_path` | Motion extractor weights (derived) | Computed as `denoising_unet_path.replace('denoising_unet', 'motion_extractor')` |
| `image_encoder_path` | CLIP image encoder path | `pretrained_weights/sd-image-variations-diffusers/image_encoder` |

**Sources:** [inference_offline.py:56-126]()

### Inference Parameters

Parameters controlling the generation process:

| Configuration Key | Purpose | Typical Value |
|------------------|---------|---------------|
| `num_inference_steps` | Number of denoising steps | 4 (for DDIM) |
| `guidance_scale` | Classifier-free guidance strength | 1.0 (disabled) |
| `temporal_window_size` | Sliding window size | 4 frames |
| `temporal_adaptive_step` | Adaptive step size | 4 |
| `temporal_kv_cache` | Enable KV cache for temporal attention | True |

**Sources:** [src/pipelines/pipeline_pose2vid.py:455-458]()

### Hardware and Optimization

Settings affecting hardware usage and performance:

| Configuration Key | Purpose | Values |
|------------------|---------|--------|
| `weight_dtype` | Model weight precision | `fp16`, `fp32` |
| `device` | Target device | `cuda`, `cpu` |
| `use_xformers` | Enable xFormers attention | Boolean |
| `stream_gen` | Streaming generation strategy | Boolean |
| `acceleration` | Acceleration mode (online) | `none`, `xformers`, `tensorrt` |

**Sources:** [inference_offline.py:38-39](), [inference_offline.py:51-54](), [README.md:151]()

---

## Configuration Best Practices

### Memory-Constrained Scenarios

For GPUs with limited VRAM (~12GB), use these configuration settings:

```yaml
# Enable streaming generation for memory efficiency
stream_gen: true

# Use fp16 for reduced memory usage
weight_dtype: fp16

# Enable xFormers for memory-efficient attention
use_xformers: true
```

**Command-line equivalent:**
```bash
python inference_offline.py --stream_gen True --use_xformers True
```

**Sources:** [README.md:104-112]()

### RTX 50-Series (Blackwell) Compatibility

For RTX 50-Series GPUs where xFormers is not yet fully compatible:

```bash
python inference_offline.py --use_xformers False
python inference_online.py --acceleration none
```

**Sources:** [README.md:109-112](), [README.md:151]()

### TensorRT Optimization

For maximum performance with TensorRT:

```bash
# Convert models to TensorRT (one-time setup)
python torch2trt.py

# Run inference with TensorRT acceleration
python inference_online.py --acceleration tensorrt
```

**Sources:** [README.md:125-152]()

---

## Configuration File Discovery

The system locates configuration files using these patterns:

```mermaid
graph TB
    subgraph "Default Paths"
        DefaultOffline["configs/prompts/<br/>personalive_offline.yaml"]
        DefaultOnline["configs/prompts/<br/>personalive_online.yaml"]
    end
    
    subgraph "Override Methods"
        CLIConfig["--config path/to/config.yaml"]
        EnvVar["Environment variable<br/>(if implemented)"]
    end
    
    subgraph "Referenced Configs"
        InferenceConfig["Loaded from<br/>config.inference_config"]
    end
    
    CLIConfig -.overrides.-> DefaultOffline
    CLIConfig -.overrides.-> DefaultOnline
    
    DefaultOffline -.references.-> InferenceConfig
    DefaultOnline -.references.-> InferenceConfig
```

**Sources:** [inference_offline.py:31]()

---

## Related Documentation

- For detailed parameter descriptions and valid value ranges, see [Parameter Reference](#7.2)
- For configuration-specific to offline mode, see [Offline Inference](#4.1)
- For configuration-specific to online mode, see [Online Inference](#4.2)
- For acceleration configuration details, see [Acceleration and Optimization](#4.3)
- For TensorRT conversion settings, see [torch2trt.py]() conversion script

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



## Overview

PersonaLive uses OmegaConf for hierarchical YAML-based configuration management. This document explains how configuration files are structured, loaded, and merged at runtime, and how to override settings via command-line arguments or programmatically. For detailed parameter documentation, see page 7.2.

The configuration system provides:
- **Type safety**: OmegaConf validates data types at runtime
- **Hierarchical composition**: Mode configs reference shared inference settings
- **CLI overrides**: Command-line arguments override file-based settings
- **DictConfig objects**: Dot-notation access to nested parameters

Sources: [inference_offline.py:13](), [src/wrapper.py:1]()

---

## OmegaConf Library

PersonaLive uses OmegaConf, a YAML-based configuration framework that provides structured access to configuration parameters.

**Key OmegaConf Operations**:

| Operation | Code Example | Purpose |
|-----------|--------------|---------|
| **Load YAML** | `config = OmegaConf.load(path)` | Parse YAML file into DictConfig object |
| **Access nested keys** | `config.vae_path` or `config['vae_path']` | Dot-notation or dict-style access |
| **Convert to dict** | `OmegaConf.to_container(config)` | Convert DictConfig to native Python dict |
| **Merge configs** | `OmegaConf.merge(base, override)` | Combine multiple configurations |
| **Get with default** | `config.get('key', default)` | Safe access with fallback value |

**DictConfig vs dict**: OmegaConf returns `DictConfig` objects that behave like dictionaries but provide additional validation, interpolation, and structured access. Some libraries (like diffusers schedulers) require native Python dicts, necessitating `OmegaConf.to_container()` conversion.

Sources: [inference_offline.py:13,49,60,80-82](), [src/wrapper.py:31,47-50]()

---

## Configuration File Hierarchy

The configuration system uses a two-level hierarchy where mode-specific configs reference shared inference settings:

```mermaid
graph TB
    subgraph "CLI Entry Points"
        offline_py["inference_offline.py<br/>--config argument"]
        online_py["inference_online.py<br/>--config_path argument"]
        wrapper["Pipeline/Wrapper classes"]
    end
    
    subgraph "Level 1: Mode Configurations"
        offline_yaml["configs/prompts/personalive_offline.yaml"]
        online_yaml["configs/prompts/personalive_online.yaml"]
    end
    
    subgraph "Level 2: Shared Configuration"
        inference_yaml["configs/inference/inference_stage3.yaml"]
    end
    
    subgraph "Configuration Content"
        mode_params["Mode-Specific:<br/>- Model weight paths<br/>- Runtime parameters<br/>- Test cases"]
        arch_params["Architecture:<br/>- unet_additional_kwargs<br/>- motion_module_kwargs<br/>- temporal_module_kwargs<br/>- noise_scheduler_kwargs"]
    end
    
    offline_py -->|"OmegaConf.load()"| offline_yaml
    online_py -->|"OmegaConf.load()"| online_yaml
    wrapper -->|"OmegaConf.load()"| online_yaml
    
    offline_yaml -->|"inference_config key"| inference_yaml
    online_yaml -->|"inference_config key"| inference_yaml
    
    offline_yaml --> mode_params
    online_yaml --> mode_params
    inference_yaml --> arch_params
```

**Design Rationale**: Separating mode-specific settings (model paths, runtime params) from architecture settings (UNet structure, scheduler) allows users to experiment with different model checkpoints or runtime configurations without modifying core network architecture definitions.

Sources: [inference_offline.py:31,49,60](), [configs/prompts/personalive_offline.yaml:8](), [configs/prompts/personalive_online.yaml:27]()

---

## Configuration Loading Mechanism

The following sequence shows how configurations are loaded and merged:

**Loading Sequence Diagram**:

```mermaid
graph TB
    entry["Entry Point<br/>(inference_offline.py)"]
    parse_args["Parse CLI Arguments<br/>argparse.ArgumentParser()"]
    load_mode["Load Mode Config<br/>OmegaConf.load(args.config)"]
    mode_cfg["DictConfig Object<br/>config.vae_path<br/>config.inference_config"]
    
    extract_path["Extract inference_config<br/>Path string"]
    load_inference["Load Inference Config<br/>OmegaConf.load(config.inference_config)"]
    infer_cfg["DictConfig Object<br/>infer_config.unet_additional_kwargs"]
    
    convert["Convert to Native Dict<br/>OmegaConf.to_container()"]
    sched_kwargs["Python dict<br/>For DDIMScheduler(**kwargs)"]
    
    init_models["Initialize Models<br/>Load weights from config.paths<br/>Architecture from infer_config"]
    
    entry --> parse_args
    parse_args --> load_mode
    load_mode --> mode_cfg
    mode_cfg --> extract_path
    extract_path --> load_inference
    load_inference --> infer_cfg
    infer_cfg --> convert
    convert --> sched_kwargs
    
    mode_cfg --> init_models
    infer_cfg --> init_models
    sched_kwargs --> init_models
```

**Code Implementation**:

Offline inference loading [inference_offline.py:46-83]():
```python
# 1. Load mode-specific config
config = OmegaConf.load(args.config)

# 2. Load referenced inference config
infer_config = OmegaConf.load(config.inference_config)

# 3. Convert nested config to dict for scheduler
sched_kwargs = OmegaConf.to_container(
    OmegaConf.load(config.inference_config).noise_scheduler_kwargs
)
scheduler = DDIMScheduler(**sched_kwargs)

# 4. Use config paths for model loading
vae = AutoencoderKL.from_pretrained(config.vae_path)
denoising_unet = UNet3DConditionModel.from_pretrained_2d(
    config.pretrained_base_model_path,
    unet_additional_kwargs=infer_config.unet_additional_kwargs,
)
```

Wrapper class loading [src/wrapper.py:31,47-50]():
```python
# Load config in __init__
cfg = OmegaConf.load(args.config_path)

# Load nested inference config
infer_config = OmegaConf.load(cfg.inference_config)
sched_kwargs = OmegaConf.to_container(infer_config.noise_scheduler_kwargs)
```

Sources: [inference_offline.py:46-83](), [src/wrapper.py:31,47-50]()

---

## YAML File Structure

Configuration files use standard YAML syntax with nested key-value pairs. Below are representative examples of each configuration type.

**Mode Configuration Structure** (`personalive_offline.yaml`):
```yaml
# Model paths (absolute or relative)
pretrained_base_model_path: "./pretrained_weights/sd-image-variations-diffusers"
vae_path: "./pretrained_weights/sd-vae-ft-mse"
denoising_unet_path: "./pretrained_weights/personalive/denoising_unet.pth"

# Reference to shared inference config
inference_config: "configs/inference/inference_stage3.yaml"

# Data type for model weights
weight_dtype: "fp16"

# Test cases for batch processing
test_cases:
  "assets/reference_image.png":
    - "assets/driving_video.mp4"
```

**Inference Configuration Structure** (`inference_stage3.yaml`):
```yaml
# UNet architecture parameters
unet_additional_kwargs:
  use_motion_module: true
  motion_module_resolutions: [1, 2, 4, 8]
  use_temporal_module: true

# Motion module architecture
motion_module_kwargs:
  num_attention_heads: 8
  cross_attention_dim: 16
  attention_block_types:
    - Spatial_Cross
    - Spatial_Cross

# Diffusion scheduler parameters
noise_scheduler_kwargs:
  beta_start: 0.00085
  beta_end: 0.02
  beta_schedule: "scaled_linear"
  prediction_type: "epsilon"
  
sampler: "DDIM"
```

**Key YAML Features Used**:
- Nested dictionaries for grouped parameters
- Lists/arrays for multi-value parameters (`motion_module_resolutions`)
- String paths for file references
- Boolean flags for feature toggles
- Numeric types (int/float) for hyperparameters

Sources: [configs/prompts/personalive_offline.yaml:1-13](), [configs/inference/inference_stage3.yaml:1-47]()

---

## Parameter Categories by Configuration Type

### Offline Configuration Parameters

The offline configuration [configs/prompts/personalive_offline.yaml:1-13]() contains:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `pretrained_base_model_path` | Path | Stable Diffusion base model directory |
| `image_encoder_path` | Path | CLIP image encoder for semantic embeddings |
| `vae_path` | Path | VAE model for latent encoding/decoding |
| `vae_tiny_path` | Path | Tiny VAE for faster preview generation |
| `denoising_unet_path` | Path | PersonaLive denoising UNet weights |
| `inference_config` | Path | Reference to inference_stage3.yaml |
| `weight_dtype` | String | Model precision (fp16/fp32) |
| `test_cases` | Dict | Mapping of reference images to driving videos |

### Online Configuration Parameters

The online configuration [configs/prompts/personalive_online.yaml:1-28]() extends offline with:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `batch_size` | Integer | Number of frames processed simultaneously |
| `height` / `width` | Integer | Output video resolution |
| `temporal_adaptive_step` | Integer | Frame advancement per temporal window |
| `temporal_window_size` | Integer | Frames per diffusion window |
| `num_inference_steps` | Integer | DDIM denoising iterations (4 for real-time) |
| `fps` | Integer | Target frames per second |
| `reference_unet_weight_path` | Path | Reference UNet for appearance encoding |
| `pose_guider_path` | Path | Pose conditioning network weights |
| `motion_encoder_path` | Path | Motion feature encoder weights |
| `temporal_module_path` | Path | Temporal consistency module weights |
| `pose_encoder_path` | Path | Pose keypoint extractor weights |
| `onnx_path` | Path | Exported ONNX model location |
| `onnx_opt_path` | Path | Optimized ONNX model location |
| `tensorrt_target_model` | Path | Compiled TensorRT engine location |
| `seed` | Integer | Random seed for reproducibility |

### Inference Stage Configuration Parameters

The inference configuration [configs/inference/inference_stage3.yaml:1-47]() defines:

| Parameter Group | Key Parameters | Purpose |
|----------------|----------------|---------|
| `unet_additional_kwargs` | `use_motion_module`, `motion_module_resolutions`, `motion_module_type` | Configures spatial motion modules at resolutions [1,2,4,8] |
| `motion_module_kwargs` | `num_attention_heads`, `cross_attention_dim`, `attention_block_types` | Motion module architecture: 8 attention heads, spatial-cross attention blocks |
| `temporal_module_kwargs` | `temporal_position_encoding`, `temporal_position_encoding_max_len` | Temporal module with self-attention and position encoding up to 32 frames |
| `noise_scheduler_kwargs` | `beta_start`, `beta_end`, `beta_schedule`, `prediction_type` | DDIM scheduler with scaled_linear schedule (0.00085 to 0.02) |
| `sampler` | N/A | Diffusion sampler type (DDIM) |

Sources: `configs/inference/inference_stage3.yaml:1-47`

---

## Configuration Loading Flow

```mermaid
graph TB
    subgraph "Initialization"
        Script["inference_offline.py or<br/>inference_online.py"]
        LoadConfig["Load Mode YAML<br/>OmegaConf.load()"]
    end
    
    subgraph "Configuration Resolution"
        ModeConfig["Mode-Specific Config<br/>Dict[str, Any]"]
        InferenceConfigPath["inference_config parameter<br/>relative path string"]
        LoadInference["Load Inference YAML<br/>OmegaConf.load()"]
        InferenceConfig["inference_stage3 Config<br/>Dict[str, Any]"]
    end
    
    subgraph "Pipeline Construction"
        PoseVideoPipeline["Pose2VideoPipeline.__init__()"]
        UNetConfig["unet_additional_kwargs"]
        SchedulerConfig["noise_scheduler_kwargs"]
        ModelPaths["Model weight paths"]
    end
    
    Script --> LoadConfig
    LoadConfig --> ModeConfig
    ModeConfig --> InferenceConfigPath
    InferenceConfigPath --> LoadInference
    LoadInference --> InferenceConfig
    
    ModeConfig --> ModelPaths
    InferenceConfig --> UNetConfig
    InferenceConfig --> SchedulerConfig
    
    ModelPaths --> PoseVideoPipeline
    UNetConfig --> PoseVideoPipeline
    SchedulerConfig --> PoseVideoPipeline
```

**Loading Sequence**: The entry point script loads the mode-specific YAML file first. The pipeline initialization logic extracts the `inference_config` path parameter, loads the referenced inference configuration, and merges both configurations. Model weights are loaded from paths in the mode config, while architecture parameters come from the inference config. This separation allows model path flexibility without modifying core architecture settings.

Sources: `configs/prompts/personalive_offline.yaml:8`, `configs/prompts/personalive_online.yaml:27`

---

## Key Configuration Differences: Offline vs Online

| Aspect | Offline Configuration | Online Configuration |
|--------|----------------------|----------------------|
| **Model Weights** | Base models only (denoising_unet, VAE) | Complete set (6 modules including reference_unet, pose_guider, motion_encoder) |
| **Runtime Parameters** | None (defaults from code) | Explicit batch_size, temporal windows, fps, resolution |
| **Optimization Paths** | Not included | TensorRT engine paths (onnx_path, tensorrt_target_model) |
| **File Size** | 13 lines | 28 lines |
| **Test Cases** | Includes test_cases dictionary | No test cases (streaming mode) |
| **Typical Use Case** | Batch rendering pre-recorded videos | Real-time webcam streaming |

Sources: `configs/prompts/personalive_offline.yaml:1-13`, `configs/prompts/personalive_online.yaml:1-28`

---

## Critical Configuration Parameters for Real-Time Performance

The following parameters in [configs/prompts/personalive_online.yaml]() directly impact real-time performance:

| Parameter | Value | Performance Impact |
|-----------|-------|-------------------|
| `num_inference_steps` | 4 | Fewer steps = faster generation (vs typical 20-50 for quality) |
| `temporal_window_size` | 4 | Frames processed per diffusion loop |
| `temporal_adaptive_step` | 4 | Non-overlapping windows enable streaming |
| `batch_size` | 1 | Single-frame batches minimize latency |
| `tensorrt_target_model` | Required | ~2x speedup via GPU kernel fusion |

**Trade-off**: The configuration sacrifices generation quality (4 inference steps) for real-time capability. Offline mode typically uses 20-50 steps for higher quality output.

Sources: `configs/prompts/personalive_online.yaml:1-10,25`

---

## Architecture Configuration Components

The [configs/inference/inference_stage3.yaml]() defines three nested parameter groups:

### UNet Architecture Configuration

```yaml
unet_additional_kwargs:
  use_motion_module: true
  motion_module_resolutions: [1, 2, 4, 8]
  use_temporal_module: true
```

**Multi-Resolution Motion Modules**: The configuration enables motion modules at four resolution levels (1x, 2x, 4x, 8x downsampling), allowing the network to capture motion at different spatial scales. The `motion_module_mid_block` parameter adds motion processing to the UNet bottleneck.

### Motion Module Configuration

```yaml
motion_module_kwargs:
  num_attention_heads: 8
  attention_block_types:
    - Spatial_Cross
    - Spatial_Cross
  cross_attention_dim: 16
```

**Spatial-Cross Attention**: The motion module uses two spatial-cross attention blocks with 8 attention heads and 16-dimensional cross-attention embeddings for conditioning on pose and reference features.

### Temporal Module Configuration

```yaml
temporal_module_kwargs:
  num_attention_heads: 8
  attention_block_types:
    - Temporal_Self
    - Temporal_Self
  temporal_position_encoding: true
  temporal_position_encoding_max_len: 32
```

**Temporal Self-Attention**: The temporal module maintains consistency across frames using temporal self-attention with sinusoidal position encodings supporting up to 32 frames. This enables the model to understand frame ordering and temporal relationships.

Sources: `configs/inference/inference_stage3.yaml:1-35`

---

## Noise Scheduler Configuration

The diffusion process is controlled by [configs/inference/inference_stage3.yaml:38-47]():

| Parameter | Value | Effect |
|-----------|-------|--------|
| `beta_start` | 0.00085 | Initial noise level (low = subtle start) |
| `beta_end` | 0.02 | Final noise level (determines total noise added) |
| `beta_schedule` | "scaled_linear" | Linear interpolation scaled by timesteps |
| `prediction_type` | "epsilon" | Network predicts noise (not x0 or velocity) |
| `timestep_spacing` | "trailing" | Timestep distribution strategy |
| `steps_offset` | 1 | Offset applied to timestep schedule |
| `clip_sample` | false | Allow latents outside [-1, 1] range |
| `sampler` | "DDIM" | Deterministic denoising implicit model |

**DDIM Scheduler**: The configuration uses the DDIM sampler with epsilon prediction, which allows reducing inference steps from 1000 (training) to 4 (real-time inference) while maintaining reasonable quality. The `scaled_linear` schedule provides smooth noise reduction across timesteps.

Sources: `configs/inference/inference_stage3.yaml:38-47`

---

## Configuration Extension Points

The hierarchical design allows extensions without modifying core files:

```mermaid
graph TB
    BaseConfig["inference_stage3.yaml<br/>(never modified)"]
    
    CustomOffline["custom_offline.yaml"]
    CustomOnline["custom_online.yaml"]
    ExperimentConfig["experiment_config.yaml"]
    
    CustomOffline -->|"inference_config"| BaseConfig
    CustomOnline -->|"inference_config"| BaseConfig
    ExperimentConfig -->|"inference_config"| BaseConfig
    
    CustomOffline --> CustomPaths["Custom model paths<br/>weight_dtype: fp32"]
    CustomOnline --> CustomParams["Custom runtime<br/>num_inference_steps: 8"]
    ExperimentConfig --> ExpSettings["Experiment settings<br/>batch_size: 4"]
```

**Extension Pattern**: Users can create custom mode configurations that reference the same `inference_stage3.yaml`, allowing experimentation with different model weights, runtime parameters, or quality settings while maintaining consistent architecture. The base inference configuration remains unchanged, ensuring reproducibility.

Sources: `configs/prompts/personalive_offline.yaml:8`, `configs/prompts/personalive_online.yaml:27`

---

# Page: Parameter Reference

# Parameter Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- inference_online.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py

</details>



This page provides a complete reference of all configuration parameters available in PersonaLive for both offline and online inference modes. For information about how to use these parameters in practice, see [Offline Inference](#4.1) and [Online Inference](#4.2). For details on the configuration system architecture, see [Configuration System](#7.1).

---

## Configuration Parameter Flow

The following diagram shows how configuration parameters are loaded and used across different inference modes:

```mermaid
graph TB
    subgraph "Configuration Sources"
        CLI_Offline["inference_offline.py<br/>Command-line Args"]
        CLI_Online["inference_online.py<br/>Command-line Args"]
        YAML_Offline["personalive_offline.yaml<br/>Config File"]
        YAML_Online["personalive_online.yaml<br/>Config File"]
        InferConfig["inference_config.yaml<br/>Model Settings"]
    end
    
    subgraph "Configuration Loading"
        ArgParse["argparse.ArgumentParser<br/>CLI Parsing"]
        OmegaConf["OmegaConf.load()<br/>YAML Loading"]
        ConfigMerge["Config Merge<br/>CLI overrides YAML"]
    end
    
    subgraph "Runtime Components"
        Pipeline["Pose2VideoPipeline<br/>Generation Pipeline"]
        Wrapper["PersonaLive Wrapper<br/>Model Wrapper"]
        WebServer["FastAPI Server<br/>Online Server"]
        Scheduler["DDIMScheduler<br/>Denoising Scheduler"]
    end
    
    CLI_Offline --> ArgParse
    CLI_Online --> ArgParse
    YAML_Offline --> OmegaConf
    YAML_Online --> OmegaConf
    InferConfig --> OmegaConf
    
    ArgParse --> ConfigMerge
    OmegaConf --> ConfigMerge
    
    ConfigMerge --> Pipeline
    ConfigMerge --> Wrapper
    ConfigMerge --> WebServer
    ConfigMerge --> Scheduler
```

**Sources:** [inference_offline.py:29-44](), [inference_online.py:1-329](), [src/pipelines/pipeline_pose2vid.py:1-963]()

---

## Offline Inference Parameters

### Command-Line Arguments

The `inference_offline.py` script accepts the following command-line parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--config` | str | `configs/prompts/personalive_offline.yaml` | Path to configuration YAML file |
| `--name` | str | `personalive_offline` | Name for the output directory |
| `-W` | int | 512 | Output video width in pixels |
| `-H` | int | 512 | Output video height in pixels |
| `-L` | int | 100 | Maximum number of frames to generate |
| `--seed` | int | 42 | Random seed for reproducibility |
| `--device` | str | `cuda` | Device to use (`cuda` or `cpu`) |
| `--use_xformers` | bool | True | Enable xFormers memory efficient attention |
| `--stream_gen` | bool | True | Use streaming generation strategy to reduce VRAM |
| `--reference_image` | str | `''` | Path to reference image (overrides config) |
| `--driving_video` | str | `''` | Path to driving video (overrides config) |

**Sources:** [inference_offline.py:29-44]()

### Configuration File Structure

The offline configuration file (`personalive_offline.yaml`) contains the following parameter groups:

```mermaid
graph TB
    subgraph "personalive_offline.yaml"
        TestCases["test_cases<br/>Input Pairs"]
        WeightPaths["Weight Paths"]
        InferenceConfig["inference_config<br/>Reference"]
        DType["weight_dtype<br/>Model Precision"]
    end
    
    subgraph "Weight Paths"
        VAEPath["vae_path"]
        BaseModel["pretrained_base_model_path"]
        ImageEnc["image_encoder_path"]
        DenoisingUNet["denoising_unet_path"]
    end
    
    subgraph "Inference Config Reference"
        UNetKwargs["unet_additional_kwargs"]
        SchedulerKwargs["noise_scheduler_kwargs"]
    end
    
    TestCases --> Pipeline["Pipeline Execution"]
    WeightPaths --> ModelLoad["Model Loading"]
    InferenceConfig --> UNetKwargs
    InferenceConfig --> SchedulerKwargs
    DType --> ModelLoad
    
    ModelLoad --> Pipeline
    UNetKwargs --> Pipeline
    SchedulerKwargs --> Pipeline
```

**Sources:** [inference_offline.py:49-127]()

#### Model Path Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `vae_path` | str | Path to VAE model directory (e.g., `pretrained_weights/sd-vae-ft-mse`) |
| `pretrained_base_model_path` | str | Path to base Stable Diffusion model directory |
| `image_encoder_path` | str | Path to CLIP image encoder directory |
| `denoising_unet_path` | str | Path to denoising UNet weights (`.pth` file) |
| `inference_config` | str | Path to inference configuration YAML file |
| `weight_dtype` | str | Model precision: `fp16` or `fp32` |

**Sources:** [inference_offline.py:49-127]()

#### Test Cases Structure

The `test_cases` parameter defines input pairs for batch processing:

```yaml
test_cases:
  "path/to/reference_image.jpg":
    - "path/to/driving_video1.mp4"
    - "path/to/driving_video2.mp4"
  "path/to/another_reference.png":
    - "path/to/driving_video3.mp4"
```

**Sources:** [inference_offline.py:174-188]()

---

## Online Inference Parameters

### Command-Line Arguments

The `inference_online.py` script accepts these parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--acceleration` | str | `none` | Acceleration mode: `none`, `xformers`, or `tensorrt` |
| Additional parameters are loaded from `webcam/config.py` |

**Sources:** [inference_online.py:288-300](), [README.md:149-153]()

### Server Configuration Parameters

These parameters control the FastAPI web server behavior:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | str | `0.0.0.0` | Server host address |
| `port` | int | 7860 | Server port number |
| `reload` | bool | False | Enable auto-reload on code changes |
| `ssl_certfile` | str | None | Path to SSL certificate file |
| `ssl_keyfile` | str | None | Path to SSL key file |
| `max_queue_size` | int | Varies | Maximum size of per-user input/output queues |

**Sources:** [inference_online.py:309-316](), [webcam/config.py]()

### WebSocket and Streaming Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `THROTTLE` | float | 0.001 | Minimum sleep time between prediction checks (seconds) |
| `MIN_FPS` | int | 10 | Minimum display frame rate |
| `MAX_FPS` | int | 30 | Maximum display frame rate |
| `SMOOTHING` | float | 0.8 | EMA smoothing factor for adaptive FPS |

**Sources:** [inference_online.py:29](), [inference_online.py:121-123]()

---

## Pipeline Generation Parameters

### Core Generation Parameters

These parameters control the diffusion generation process in both `Pose2VideoPipeline` and `Pose2VideoPipeline_Stream`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_inference_steps` | int | 4 | Number of denoising steps (must be divisible by `temporal_adaptive_step`) |
| `guidance_scale` | float | 1.0 | Classifier-free guidance scale (1.0 = no guidance) |
| `eta` | float | 0.0 | DDIM scheduler eta parameter (noise factor) |
| `width` | int | 512 | Output video width in pixels |
| `height` | int | 512 | Output video height in pixels |
| `video_length` | int | Varies | Total number of frames to generate (must be divisible by `temporal_window_size`) |
| `generator` | torch.Generator | None | Random number generator for reproducibility |

**Sources:** [src/pipelines/pipeline_pose2vid.py:440-460](), [src/pipelines/pipeline_pose2vid.py:748-768]()

### Temporal Processing Parameters

These parameters control the temporal windowing and adaptive processing mechanisms:

```mermaid
graph LR
    subgraph "Temporal Window Parameters"
        TWS["temporal_window_size<br/>Default: 4"]
        TAS["temporal_adaptive_step<br/>Default: 4"]
        TKV["temporal_kv_cache<br/>Default: True"]
    end
    
    subgraph "Derived Values"
        Windows["windows = video_length /<br/>temporal_window_size"]
        Jump["jump = num_inference_steps /<br/>temporal_adaptive_step"]
        Padding["padding_num = (TAS-1) * TWS"]
    end
    
    subgraph "Effects"
        MemUsage["Memory Usage<br/>Smaller TWS = Less VRAM"]
        SmoothTrans["Temporal Smoothness<br/>Larger overlap = smoother"]
        Speed["Processing Speed<br/>Larger TWS = faster"]
    end
    
    TWS --> Windows
    TAS --> Jump
    TAS --> Padding
    TWS --> Padding
    
    Windows --> Speed
    Padding --> SmoothTrans
    TWS --> MemUsage
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:455-476](), [src/pipelines/pipeline_pose2vid.py:769-782]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `temporal_window_size` | int | 4 | Number of frames processed in each temporal window |
| `temporal_adaptive_step` | int | 4 | Number of overlapping windows for adaptive processing |
| `temporal_kv_cache` | bool | True | Enable key-value caching in reference attention |
| `decode_chunk_size` | int | 16 | Batch size for VAE decoding (memory vs speed tradeoff) |

**Notes:**
- `video_length` must be divisible by `temporal_window_size`
- `num_inference_steps` must be divisible by `temporal_adaptive_step`
- Smaller `temporal_window_size` reduces VRAM usage but increases processing time
- `padding_num` is automatically calculated as `(temporal_adaptive_step - 1) * temporal_window_size`

**Sources:** [src/pipelines/pipeline_pose2vid.py:455-476](), [src/pipelines/pipeline_pose2vid.py:525-536]()

---

## Model Component Parameters

### VAE Decoder Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `decode_chunk_size` | int | 16 (standard)<br/>16 (streaming) | Number of frames to decode simultaneously |
| VAE scaling factor | float | 0.18215 | Latent space scaling constant |

**Sources:** [src/pipelines/pipeline_pose2vid.py:128-140](), [src/pipelines/pipeline_pose2vid.py:733-745]()

### Motion and Pose Parameters

These parameters control the motion encoder and pose guidance system:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_kp` | int | 21 | Number of 3D keypoints for motion extraction |
| `motion_threshold` | float | 17.0 | Distance threshold for adding frames to motion bank |
| `max_history_keyframes` | int | 4 | Maximum history keyframes (1 reference + 3 adaptive) |
| `face_crop_height` | int | 224 | Height for face patch input to motion encoder |
| `face_crop_width` | int | 224 | Width for face patch input to motion encoder |
| `pose_input_size` | int | 256 | Input size for pose encoder (3D keypoint extraction) |

**Sources:** [inference_offline.py:72-74](), [src/pipelines/pipeline_pose2vid.py:538-577](), [src/pipelines/pipeline_pose2vid.py:608-611]()

### CLIP Image Encoder Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `clip_input_size` | int | 224 | Input image size for CLIP encoder |
| CLIP embedding dimension | int | Model-dependent | Output embedding dimension |

**Sources:** [src/pipelines/pipeline_pose2vid.py:480-493]()

---

## Scheduler Parameters

The `DDIMScheduler` configuration from `inference_config.yaml`:

```mermaid
graph TB
    subgraph "noise_scheduler_kwargs"
        NumSteps["num_train_timesteps: 1000"]
        BetaStart["beta_start: 0.00085"]
        BetaEnd["beta_end: 0.012"]
        BetaSched["beta_schedule: scaled_linear"]
        ClipSample["clip_sample: False"]
        SetAlphas["set_alpha_to_one: False"]
        Steps["steps_offset: 1"]
        Predict["prediction_type: epsilon"]
    end
    
    subgraph "Runtime Timesteps"
        FixedTS["timesteps = [999, 666, 333, 0]"]
        StepLength["step_length = 333"]
    end
    
    NumSteps --> FixedTS
    BetaStart --> FixedTS
    BetaEnd --> FixedTS
    BetaSched --> FixedTS
    
    FixedTS --> Denoising["Denoising Loop"]
    StepLength --> Denoising
```

**Sources:** [inference_offline.py:80-83](), [src/pipelines/pipeline_pose2vid.py:472-473]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_train_timesteps` | int | 1000 | Total timesteps used during training |
| `beta_start` | float | 0.00085 | Starting noise schedule value |
| `beta_end` | float | 0.012 | Ending noise schedule value |
| `beta_schedule` | str | `scaled_linear` | Noise schedule type |
| `clip_sample` | bool | False | Whether to clip denoised samples to [-1, 1] |
| `set_alpha_to_one` | bool | False | Whether to set final alpha to 1 |
| `steps_offset` | int | 1 | Offset for timestep indexing |
| `prediction_type` | str | `epsilon` | Type of prediction: `epsilon`, `sample`, or `v_prediction` |

**Fixed Runtime Values:**
- Timesteps are fixed to `[999, 666, 333, 0]` for 4-step inference
- Step length is set to 333 via `scheduler.set_step_length(333)`

**Sources:** [inference_offline.py:80-83](), [src/pipelines/pipeline_pose2vid.py:472-473]()

---

## UNet Architecture Parameters

### UNet Additional Kwargs

These parameters are loaded from `inference_config.yaml` and control the 3D UNet architecture:

```yaml
unet_additional_kwargs:
  use_motion_module: true
  motion_module_resolutions: [1, 2, 4, 8]
  motion_module_mid_block: false
  motion_module_decoder_only: false
  motion_module_type: "Vanilla"
  motion_module_kwargs:
    num_attention_heads: 8
    num_transformer_block: 1
    attention_block_types: ["Temporal_Self", "Temporal_Self"]
    temporal_position_encoding: true
    temporal_position_encoding_max_len: 32
    temporal_attention_dim_div: 1
```

**Sources:** [inference_offline.py:60-70]()

| Parameter | Type | Description |
|-----------|------|-------------|
| `use_motion_module` | bool | Enable temporal motion modules |
| `motion_module_resolutions` | list[int] | Resolution levels where motion modules are applied |
| `motion_module_mid_block` | bool | Apply motion module to middle block |
| `motion_module_decoder_only` | bool | Apply motion modules only in decoder |
| `motion_module_type` | str | Type of motion module (e.g., `Vanilla`) |
| `num_attention_heads` | int | Number of attention heads in temporal modules |
| `num_transformer_block` | int | Number of transformer blocks per temporal module |
| `attention_block_types` | list[str] | Types of attention blocks |
| `temporal_position_encoding` | bool | Enable position encoding for temporal attention |
| `temporal_position_encoding_max_len` | int | Maximum sequence length for position encoding |
| `temporal_attention_dim_div` | int | Dimension divisor for temporal attention |

**Sources:** [inference_offline.py:60-70]()

---

## Reference Attention Control Parameters

The `ReferenceAttentionControl` system manages how reference image features are injected into the generation process:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `mode` | str | `write`/`read` | Writer mode for reference UNet, reader mode for denoising UNet |
| `do_classifier_free_guidance` | bool | Varies | Enable CFG (duplicates features for conditional/unconditional) |
| `batch_size` | int | 1 | Number of samples in batch |
| `fusion_blocks` | str | `full` | Which blocks to fuse: `full`, `midup`, or specific indices |
| `cache_kv` | bool | True | Cache key-value pairs for history keyframes |

**Sources:** [src/pipelines/pipeline_pose2vid.py:495-509](), [src/pipelines/pipeline_pose2vid.py:794-808]()

---

## Motion Bank and History Keyframe Parameters

These parameters control the adaptive history keyframe mechanism:

```mermaid
graph TB
    subgraph "Motion Bank System"
        InitBank["Initial Bank<br/>neg_motion_hidden_states"]
        NewMotion["New Motion Features<br/>motion_hidden_states"]
        Threshold["Distance Threshold<br/>Default: 17.0"]
        MaxKF["Max Keyframes<br/>1 reference + 3 adaptive"]
    end
    
    subgraph "Distance Calculation"
        CalcDis["calculate_dis()<br/>L2 distance"]
        MinDist["min_dist > threshold"]
        AddFlag["add_flag = True"]
    end
    
    subgraph "Reference Update"
        UpdateRef["Update Reference UNet"]
        UpdateHKF["update_hkf()<br/>Add to history"]
    end
    
    InitBank --> CalcDis
    NewMotion --> CalcDis
    CalcDis --> MinDist
    Threshold --> MinDist
    MinDist --> AddFlag
    
    AddFlag --> UpdateRef
    UpdateRef --> UpdateHKF
    MaxKF --> UpdateHKF
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:414-437](), [src/pipelines/pipeline_pose2vid.py:608-678]()

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `threshold` | float | 17.0 | L2 distance threshold for adding new history keyframe |
| `max_history_keyframes` | int | 4 | Maximum number of keyframes in motion bank |
| `start_adding_after` | int | `2 * temporal_adaptive_step * temporal_window_size` | Frame index after which to start checking for new keyframes |

**Key Behaviors:**
- Distance is calculated using L2 norm between flattened motion features
- New keyframe is added only if minimum distance to all existing keyframes exceeds threshold
- History keyframes are used to update reference attention control via `update_hkf()`
- Maximum of 3 adaptive keyframes plus 1 initial reference keyframe

**Sources:** [src/pipelines/pipeline_pose2vid.py:414-437](), [src/pipelines/pipeline_pose2vid.py:608-678](), [src/pipelines/pipeline_pose2vid.py:898-900]()

---

## Output and Saving Parameters

### Video Output Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `fps` | int | 25 | Output video frame rate |
| `crf` | int | 18 | Constant Rate Factor for video quality (lower = higher quality) |
| `n_rows` | int | 4 (offline) / 1 (split) | Number of rows in grid output |
| `output_type` | str | `tensor` | Output format: `tensor` or `numpy` |
| `rescale` | bool | False | Whether to rescale from [-1, 1] to [0, 1] |
| `audio_source` | str | None | Path to source video for audio extraction |

**Sources:** [inference_offline.py:252-265](), [src/utils/util.py:268-291]()

### Output Directory Structure

Offline inference creates the following directory structure:

```
results/
└── {date}--{name}/
    ├── concat_vid/          # Grid visualization with all components
    │   └── {source}_{driving}.mp4
    └── split_vid/           # Final output only
        └── {source}_{driving}.mp4
```

**Sources:** [inference_offline.py:159-168]()

---

## Memory Optimization Parameters

### Streaming Strategy Parameters

The streaming strategy (`Pose2VideoPipeline_Stream`) processes frames in smaller chunks to reduce VRAM:

| Parameter | Type | Effect | Description |
|-----------|------|--------|-------------|
| `stream_gen` | bool | Required | Enable streaming generation mode |
| Keeps only 1 temporal window in memory | - | -80% latent memory | Processes and decodes frames incrementally |
| Decodes immediately after generation | - | -50% decode memory | Doesn't accumulate all latents before decoding |
| No classifier-free guidance | bool | -50% batch size | Processes only conditional path |

**Memory Comparison:**

| Mode | Latent Memory | Decode Memory | Total VRAM |
|------|---------------|---------------|------------|
| Standard (`Pose2VideoPipeline`) | Video_length × latent_size | Video_length × frame_size | ~20GB for 100 frames |
| Streaming (`Pose2VideoPipeline_Stream`) | temporal_window_size × latent_size | temporal_window_size × frame_size | ~12GB for infinite frames |

**Sources:** [inference_offline.py:141-145](), [src/pipelines/pipeline_pose2vid.py:701-963](), [README.md:21-22]()

### xFormers Memory Efficient Attention

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `use_xformers` | bool | True | Enable xFormers efficient attention |
| Effect | - | -30-40% attention memory | Reduces memory usage in attention layers |
| Compatibility | - | Not RTX 50-series | Disable for Blackwell architecture |

**Sources:** [inference_offline.py:128-137](), [README.md:109-113]()

---

## Parameter Validation and Constraints

The following constraints are enforced at runtime:

```mermaid
graph TB
    subgraph "Required Divisibility"
        VL["video_length"]
        TWS["temporal_window_size"]
        NIS["num_inference_steps"]
        TAS["temporal_adaptive_step"]
        
        VL -->|"must be divisible by"| TWS
        NIS -->|"must be divisible by"| TAS
    end
    
    subgraph "Validation Checks"
        Assert1["assert video_length %<br/>temporal_window_size == 0"]
        Assert2["assert num_inference_steps %<br/>temporal_adaptive_step == 0"]
    end
    
    subgraph "Computed Values"
        Windows["windows = video_length /<br/>temporal_window_size"]
        Jump["jump = num_inference_steps /<br/>temporal_adaptive_step"]
        Padding["padding_num = (TAS-1) * TWS"]
    end
    
    TWS --> Assert1
    VL --> Assert1
    Assert1 --> Windows
    
    TAS --> Assert2
    NIS --> Assert2
    Assert2 --> Jump
    Assert2 --> Padding
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:461-462](), [src/pipelines/pipeline_pose2vid.py:769-770]()

### Validation Errors

| Error | Cause | Solution |
|-------|-------|----------|
| `temporal_adaptive_step should be divisor of num_inference_steps` | num_inference_steps not divisible by temporal_adaptive_step | Use num_inference_steps=4 with temporal_adaptive_step=4, or adjust both |
| `temporal_window_size should be divisor of video_length` | video_length not divisible by temporal_window_size | Adjust -L parameter to be multiple of 4 |
| `Shape mismatch` in interpolation | Inconsistent tensor shapes | Check that reference and driving inputs have compatible dimensions |

**Sources:** [src/pipelines/pipeline_pose2vid.py:461-462](), [src/pipelines/pipeline_pose2vid.py:396-412]()

---

## Parameter Overriding Hierarchy

Parameters are resolved in the following priority order (highest to lowest):

```mermaid
graph TB
    subgraph "Priority 1: CLI Arguments"
        CLIRef["--reference_image"]
        CLIDrive["--driving_video"]
        CLIW["-W, -H, -L"]
        CLISeed["--seed"]
    end
    
    subgraph "Priority 2: Runtime Defaults"
        RuntimeW["width, height"]
        RuntimeGen["generator"]
        RuntimeSteps["num_inference_steps"]
    end
    
    subgraph "Priority 3: YAML Config"
        YAMLTest["test_cases"]
        YAMLPaths["Model paths"]
        YAMLDtype["weight_dtype"]
    end
    
    subgraph "Priority 4: Hardcoded Defaults"
        DefaultTS["timesteps = [999,666,333,0]"]
        DefaultTWS["temporal_window_size = 4"]
        DefaultThresh["threshold = 17.0"]
    end
    
    CLIRef -->|"overrides if provided"| YAMLTest
    CLIDrive -->|"overrides if provided"| YAMLTest
    CLIW --> RuntimeW
    CLISeed --> RuntimeGen
    
    RuntimeW --> DefaultTWS
    YAMLPaths --> DefaultThresh
    RuntimeSteps --> DefaultTS
```

**Sources:** [inference_offline.py:174-177](), [src/pipelines/pipeline_pose2vid.py:440-476]()

### Example Override Patterns

**CLI Override:**
```bash
python inference_offline.py \
    --reference_image custom_ref.jpg \
    --driving_video custom_drive.mp4 \
    -L 200 \
    --use_xformers False
```

**Programmatic Override:**
```python
pipe(
    tgt_images,
    ref_image,
    face_images,
    ref_face_image,
    width=768,  # Override default 512
    height=768,  # Override default 512
    video_length=200,  # Override -L parameter
    temporal_window_size=8,  # Override default 4
)
```

**Sources:** [inference_offline.py:29-44](), [src/pipelines/pipeline_pose2vid.py:237-250]()

---

## Summary Tables

### Critical Parameters for Common Use Cases

#### Minimal VRAM (12GB GPU)
| Parameter | Value | Reason |
|-----------|-------|--------|
| `stream_gen` | True | Reduces latent memory by ~80% |
| `use_xformers` | True | Reduces attention memory by 30-40% |
| `temporal_window_size` | 4 | Standard minimal window |
| `decode_chunk_size` | 16 | Balanced decode batching |

#### Maximum Quality
| Parameter | Value | Reason |
|-----------|-------|--------|
| `stream_gen` | False | Full context for all frames |
| `guidance_scale` | 1.0 | Standard guidance |
| `crf` | 18 | High video quality encoding |
| `num_inference_steps` | 4 | Standard denoising steps |

#### Maximum Speed
| Parameter | Value | Reason |
|-----------|-------|--------|
| `acceleration` | `tensorrt` | ~2x inference speedup |
| `temporal_window_size` | 4 | Standard processing window |
| `decode_chunk_size` | 32 | Larger decode batches |
| `num_inference_steps` | 4 | Minimum steps maintained |

**Sources:** [README.md:21-22](), [README.md:125-133](), [inference_offline.py:29-44]()

### Required vs Optional Parameters

#### Required for Offline Inference
- `config` (path to YAML)
- `vae_path` (in config)
- `pretrained_base_model_path` (in config)
- `denoising_unet_path` (in config)
- `test_cases` (in config or CLI override)

#### Required for Online Inference
- `acceleration` (none/xformers/tensorrt)
- Model paths (same as offline)
- Reference image (uploaded via API before streaming)

#### Optional (Have Defaults)
- All dimensional parameters (W, H, L)
- All temporal parameters (window sizes, steps)
- All optimization parameters (xformers, streaming)
- All output parameters (fps, crf, n_rows)

**Sources:** [inference_offline.py:29-127](), [inference_online.py:214-223]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md

</details>



## Purpose and Scope

This guide is intended for developers who want to understand, modify, or extend the PersonaLive codebase. It provides an overview of the repository structure, key architectural patterns, development workflows, and extension points. This page serves as a starting point for technical contributors.

For detailed information about specific subsystems:
- **Project structure and code organization**: See [Project Structure](#8.1)
- **Dependencies and technology stack**: See [Dependencies and Technology Stack](#8.2)
- **Adding features or custom models**: See [Extending the System](#8.3)

For information about configuration and parameters, see [Configuration](#7). For understanding the architecture from a user perspective, see [System Architecture](#3).

---

## Development Workflow Overview

PersonaLive development follows a modular architecture where components are loosely coupled through well-defined interfaces. The typical development workflow involves:

1. **Environment Setup**: Installing dependencies and downloading weights
2. **Local Testing**: Running offline inference to validate changes
3. **Optimization**: Converting models to ONNX/TensorRT if needed
4. **Integration Testing**: Testing online inference and web UI
5. **Deployment**: Building frontend and starting services

```mermaid
graph TB
    subgraph "Development Cycle"
        Setup["1. Environment Setup<br/>conda, pip, weights"]
        Code["2. Code Changes<br/>src/, pipelines/"]
        TestOffline["3. Test Offline<br/>inference_offline.py"]
        TestOnline["4. Test Online<br/>inference_online.py"]
        Optimize["5. Optimize (Optional)<br/>torch2trt.py"]
        Deploy["6. Deploy<br/>web_start.sh"]
    end
    
    Setup --> Code
    Code --> TestOffline
    TestOffline --> TestOnline
    TestOnline --> Optimize
    Optimize --> Deploy
    Deploy -.iterate.-> Code
    
    TestOffline -.bugs.-> Code
    TestOnline -.bugs.-> Code
```

**Sources**: [README.md:40-175]()

---

## Repository Structure

The PersonaLive repository is organized into logical modules with clear separation of concerns:

```
PersonaLive/
├── configs/              # Configuration files (YAML)
├── src/                  # Core model wrappers and utilities
├── pipelines/            # Video generation pipelines
├── webcam/               # Web interface (FastAPI + Svelte)
│   ├── frontend/         # Svelte UI components
│   └── util.py           # WebSocket and queue management
├── tools/                # Utility scripts (download_weights.py)
├── pretrained_weights/   # Model storage directory
├── inference_offline.py  # Offline batch processing entry point
├── inference_online.py   # Online real-time entry point
└── torch2trt.py         # TensorRT conversion script
```

### Key Entry Points

The codebase has four primary entry points for different use cases:

| Entry Point | Purpose | Target User |
|-------------|---------|-------------|
| `inference_offline.py` | Batch video generation | Users, developers testing changes |
| `inference_online.py` | Real-time web streaming | End users, integration testing |
| `torch2trt.py` | Model optimization | Performance-focused developers |
| `tools/download_weights.py` | Weight management | First-time setup, CI/CD |

**Sources**: [README.md:40-175]()

---

## Code Organization Patterns

### Separation of Concerns

PersonaLive uses a layered architecture where each layer has specific responsibilities:

```mermaid
graph TB
    subgraph "Entry Layer"
        InfOffline["inference_offline.py<br/>CLI argument parsing<br/>Config loading"]
        InfOnline["inference_online.py<br/>FastAPI server<br/>WebSocket management"]
    end
    
    subgraph "Pipeline Layer"
        P2V["pipelines/pose2video_pipeline.py<br/>Pose2VideoPipeline class<br/>Batch processing logic"]
        V2V["pipelines/vid2vid.py<br/>Pipeline class<br/>Real-time processing"]
        V2VTRT["pipelines/vid2vid_trt.py<br/>Pipeline class (TensorRT)<br/>Optimized processing"]
    end
    
    subgraph "Wrapper Layer"
        WrapperPT["src/wrapper.py<br/>PersonaLive class<br/>PyTorch inference"]
        WrapperTRT["src/wrapper_trt.py<br/>PersonaLive class<br/>TensorRT inference"]
    end
    
    subgraph "Model Layer"
        Models["Model Components<br/>VAE, UNet, MotEncoder<br/>PoseGuider, CLIP"]
    end
    
    subgraph "Utility Layer"
        Config["configs/<br/>OmegaConf YAML"]
        Utils["webcam/util.py<br/>Queue, WebSocket utils"]
        Tools["tools/<br/>download_weights.py"]
    end
    
    InfOffline --> P2V
    InfOnline --> V2V
    InfOnline --> V2VTRT
    
    P2V --> WrapperPT
    V2V --> WrapperPT
    V2VTRT --> WrapperTRT
    
    WrapperPT --> Models
    WrapperTRT --> Models
    
    InfOffline --> Config
    InfOnline --> Config
    V2V --> Utils
    V2VTRT --> Utils
```

**Sources**: [README.md:96-159]()

### Interface Design Principle

PersonaLive uses consistent interfaces across similar components:

1. **Pipeline Interface**: All pipeline classes expose `__init__()`, setup methods, and generation methods
2. **Wrapper Interface**: Both `src/wrapper.py` and `src/wrapper_trt.py` implement the same high-level API
3. **Configuration Interface**: All scripts load configuration via OmegaConf from YAML files

This consistency allows swapping implementations (e.g., PyTorch ↔ TensorRT) without changing calling code.

---

## Key Code Entities and Their Roles

### Core Classes

```mermaid
graph LR
    subgraph "Pipeline Classes"
        P2V["Pose2VideoPipeline<br/>(pose2video_pipeline.py)"]
        P2VS["Pose2VideoPipeline_Stream<br/>(pose2video_pipeline.py)"]
        PipelineV2V["Pipeline<br/>(vid2vid.py)"]
        PipelineTRT["Pipeline<br/>(vid2vid_trt.py)"]
    end
    
    subgraph "Wrapper Classes"
        PLWrapper["PersonaLive<br/>(wrapper.py)"]
        PLWrapperTRT["PersonaLive<br/>(wrapper_trt.py)"]
    end
    
    subgraph "Model Components"
        VAE["AutoencoderKL"]
        RUNet["ReferenceUNet2DConditionModel"]
        DUNet["UNet3DConditionModel"]
        MotEnc["MotEncoder"]
        PoseG["PoseGuider"]
        CLIP["CLIPVisionModelWithProjection"]
    end
    
    P2V --> PLWrapper
    P2VS --> PLWrapper
    PipelineV2V --> PLWrapper
    PipelineTRT --> PLWrapperTRT
    
    PLWrapper --> VAE
    PLWrapper --> RUNet
    PLWrapper --> DUNet
    PLWrapper --> MotEnc
    PLWrapper --> PoseG
    PLWrapper --> CLIP
    
    PLWrapperTRT --> VAE
    PLWrapperTRT --> MotEnc
    PLWrapperTRT --> PoseG
    PLWrapperTRT --> CLIP
    PLWrapperTRT -.TensorRT Engine.-> RUNet
    PLWrapperTRT -.TensorRT Engine.-> DUNet
```

**Sources**: Inferred from system diagrams and [README.md:66-94]()

### Multiprocessing Architecture

PersonaLive uses Python's `multiprocessing` module for concurrent execution in online mode:

```mermaid
graph TB
    subgraph "Main Process"
        FastAPI["FastAPI Server<br/>inference_online.py"]
        ConnMgr["ConnectionManager<br/>Per-user queues"]
        PredLoop["prediction_loop()<br/>Background thread"]
    end
    
    subgraph "Worker Process (per user)"
        GenProc["generate_process()<br/>Daemon process"]
        PLModel["PersonaLive model<br/>GPU inference"]
        
        GenProc --> PLModel
    end
    
    subgraph "Communication"
        InputQ["input_queue<br/>multiprocessing.Queue"]
        OutputQ["output_queue<br/>multiprocessing.Queue"]
        EventReset["event_reset<br/>multiprocessing.Event"]
        EventFuse["event_fuse<br/>multiprocessing.Event"]
    end
    
    FastAPI --> ConnMgr
    ConnMgr --> PredLoop
    
    PredLoop --> InputQ
    InputQ --> GenProc
    GenProc --> OutputQ
    OutputQ --> PredLoop
    
    FastAPI --> EventReset
    FastAPI --> EventFuse
    EventReset --> GenProc
    EventFuse --> GenProc
```

This architecture enables:
- **Isolation**: Each user's processing runs in a separate process
- **Non-blocking**: Main server remains responsive while workers process frames
- **Resource management**: GPU memory is allocated per-process
- **Graceful shutdown**: Events coordinate clean termination

**Sources**: Inferred from system diagrams

---

## Configuration Management

PersonaLive uses OmegaConf for hierarchical configuration management:

### Configuration Files

| File | Purpose | Key Sections |
|------|---------|--------------|
| `configs/personalive_offline.yaml` | Offline inference settings | `data`, `pipeline`, `weight` |
| `configs/personalive_online.yaml` | Online inference settings | `data`, `pipeline`, `weight`, `server` |

### Configuration Loading Pattern

All entry points follow this pattern:

1. Load base configuration from YAML
2. Override with command-line arguments
3. Pass to pipeline constructors

```python
# Typical pattern used in inference_offline.py and inference_online.py
cfg = OmegaConf.load("configs/personalive_offline.yaml")
cfg = OmegaConf.merge(cfg, OmegaConf.from_cli())
pipeline = Pose2VideoPipeline(cfg)
```

**Sources**: [README.md:97-107](), inferred from system patterns

---

## Testing and Debugging Strategies

### Local Testing Workflow

For testing model changes:

1. **Modify source files** in `src/` or `pipelines/`
2. **Run offline inference** with a short video:
   ```bash
   python inference_offline.py -L 10
   ```
3. **Inspect output** in `output/` directory
4. **Check console logs** for errors or warnings

### Debugging Online Mode

For debugging real-time inference:

1. **Start server** with verbose logging:
   ```bash
   python inference_online.py --acceleration none
   ```
2. **Open browser** to `http://localhost:7860`
3. **Check server logs** for WebSocket messages
4. **Use browser DevTools** to inspect network traffic
5. **Monitor GPU memory** with `nvidia-smi`

### Performance Profiling

To identify bottlenecks:

1. Add timing instrumentation:
   ```python
   import time
   start = time.time()
   # ... code to profile ...
   print(f"Operation took {time.time() - start:.3f}s")
   ```
2. Use PyTorch profiler for GPU operations
3. Monitor queue sizes in multiprocessing pipelines

**Sources**: [README.md:160-164](), general development practices

---

## Common Development Tasks

### Adding a New Configuration Parameter

1. Add parameter to relevant YAML file in `configs/`
2. Access in code via `cfg.section.parameter`
3. Document in configuration reference (see [Parameter Reference](#7.2))

### Modifying Model Components

1. Locate component in `src/` or model definitions
2. Make changes while preserving interface
3. Test with offline inference first
4. Rebuild TensorRT engines if affected: `python torch2trt.py`

### Extending Web Interface

1. Modify Svelte components in `webcam/frontend/src/`
2. Add API endpoints in [inference_online.py]()
3. Rebuild frontend: `source web_start.sh`
4. Test in browser

**Sources**: [README.md:40-175]()

---

## Version Control and Collaboration

### Repository Structure for Contributors

When contributing:

1. **Fork repository** on GitHub
2. **Create feature branch**: `git checkout -b feature/my-feature`
3. **Make changes** following code organization patterns
4. **Test thoroughly** using both offline and online modes
5. **Submit pull request** with clear description

### Code Style Guidelines

PersonaLive follows standard Python conventions:

- **PEP 8** for code formatting
- **Type hints** for function signatures
- **Docstrings** for public APIs
- **Clear variable names** that match domain concepts

---

## Weight Management for Developers

### Weight Directory Structure

```
pretrained_weights/
├── personalive/              # Custom PersonaLive components
│   ├── denoising_unet.pth
│   ├── motion_encoder.pth
│   ├── motion_extractor.pth
│   ├── pose_guider.pth
│   ├── reference_unet.pth
│   └── temporal_module.pth
├── sd-image-variations-diffusers/  # Base Stable Diffusion
├── sd-vae-ft-mse/                  # VAE weights
├── onnx/                           # ONNX intermediate format
└── tensorrt/                       # TensorRT optimized engines
    └── unet_work.engine
```

### Modifying Weight Loading

Weight loading logic is centralized in the wrapper classes:

- **PyTorch weights**: Loaded in [src/wrapper.py]()
- **TensorRT engines**: Loaded in [src/wrapper_trt.py]()
- **Download logic**: Implemented in [tools/download_weights.py]()

When adding new model components, update these files to handle loading.

**Sources**: [README.md:56-94]()

---

## Optimization Pipeline

### Converting Models to TensorRT

The conversion process is handled by `torch2trt.py`:

```mermaid
graph LR
    PTModel["PyTorch Model<br/>.pth files"]
    ONNX["ONNX Model<br/>pretrained_weights/onnx/"]
    TRT["TensorRT Engine<br/>pretrained_weights/tensorrt/"]
    
    PTModel -->|"torch.onnx.export()"| ONNX
    ONNX -->|"trtexec / polygraphy"| TRT
    
    TRT -.used by.-> WrapperTRT["src/wrapper_trt.py<br/>PersonaLive class"]
```

Key points for developers:

1. **Device-specific**: TensorRT engines are optimized for specific GPUs
2. **Build time**: Takes ~20 minutes on typical hardware
3. **Precision**: Uses FP16 by default for performance
4. **Compatibility**: Some operations may have slight numerical differences

**Sources**: [README.md:125-148]()

---

## Frontend Development

### Svelte Component Structure

The web frontend uses Svelte with the following key components:

| Component | File | Purpose |
|-----------|------|---------|
| Main page | `webcam/frontend/src/routes/+page.svelte` | Application shell |
| Video input | `webcam/frontend/src/lib/VideoInput.svelte` | Webcam capture |
| Image input | `webcam/frontend/src/lib/ImageInput.svelte` | Reference upload |
| Image player | `webcam/frontend/src/lib/ImagePlayer.svelte` | Result display |

### Build Process

Frontend building is automated via `web_start.sh`:

1. Install Node.js dependencies
2. Build Svelte application
3. Copy build artifacts to `webcam/frontend/build/`
4. FastAPI serves static files from build directory

**Sources**: [README.md:116-123]()

---

## Multiprocessing and Concurrency

### Queue-Based Communication

PersonaLive uses multiprocessing queues for inter-process communication:

```python
# Pattern used in vid2vid.py and vid2vid_trt.py
input_queue = multiprocessing.Queue(maxsize=max_queue_size)
output_queue = multiprocessing.Queue(maxsize=max_queue_size)

# Main process puts frames
input_queue.put(driving_frame)

# Worker process gets frames
frame = input_queue.get(timeout=1.0)

# Worker process puts results
output_queue.put(result_frame)

# Main process gets results
result = output_queue.get(timeout=1.0)
```

### Event Synchronization

Events coordinate state changes between processes:

- `event_reset`: Signals worker to clear internal state
- `event_fuse`: Signals worker to process reference image

**Sources**: Inferred from system diagrams and [README.md:160-164]()

---

## Error Handling Patterns

### Common Error Scenarios

| Error Type | Location | Handling Strategy |
|------------|----------|-------------------|
| Missing weights | Wrapper initialization | Fail fast with clear message |
| CUDA out of memory | Model inference | Use streaming strategy or xformers |
| Queue timeout | WebSocket communication | Log warning, continue processing |
| Invalid input | API endpoints | Return HTTP error with details |

### Graceful Degradation

PersonaLive implements fallbacks for robustness:

1. **TensorRT unavailable**: Falls back to PyTorch
2. **xformers unavailable**: Uses standard attention (RTX 50-series)
3. **Reference not uploaded**: Blocks streaming until provided

**Sources**: [README.md:109-114](), [README.md:160-164]()

---

## Extending for Custom Use Cases

Common extension points:

1. **Custom driving sources**: Modify input processing in pipelines
2. **Alternative pose extractors**: Replace motion extractor module
3. **Custom attention mechanisms**: Modify UNet implementations
4. **New inference modes**: Create new pipeline classes following existing patterns

For detailed guidance on extensions, see [Extending the System](#8.3).

---

## Summary

PersonaLive's codebase follows a modular, layered architecture that separates concerns and enables flexible development. Key principles:

- **Entry points** provide clear usage patterns for different modes
- **Pipelines** orchestrate high-level workflows
- **Wrappers** abstract model inference details
- **Configuration** centralizes tunable parameters
- **Multiprocessing** enables concurrent real-time processing

For detailed information about specific aspects of development:
- [Project Structure](#8.1) - Detailed directory organization
- [Dependencies and Technology Stack](#8.2) - Technology choices and rationale
- [Extending the System](#8.3) - Guidelines for adding features

**Sources**: [README.md:1-255](), system architecture diagrams

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



This page provides an overview of the PersonaLive repository organization, explaining the purpose of each major directory and module. Understanding this structure is essential for navigating the codebase, locating specific functionality, and planning modifications.

For information about specific model components and their implementations, see [Model Components](#3.2). For details on the pipeline architecture, see [Pipeline Implementation](#6).

---

## Repository Layout

The PersonaLive repository follows a clear hierarchical organization separating entry points, configuration, source code, model weights, and web application components.

### Top-Level Structure

```mermaid
graph TB
    Root["PersonaLive Repository Root"]
    
    Root --> EntryPoints["Entry Points<br/>inference_offline.py<br/>inference_online.py<br/>torch2trt.py"]
    Root --> Configs["configs/"]
    Root --> Tools["tools/"]
    Root --> Src["src/"]
    Root --> Weights["pretrained_weights/"]
    Root --> Webcam["webcam/"]
    Root --> Results["results/"]
    Root --> Requirements["requirements_base.txt<br/>requirements_trt.txt"]
    
    EntryPoints --> OfflineInf["Offline Batch Processing"]
    EntryPoints --> OnlineInf["Online Real-time Streaming"]
    EntryPoints --> TRT["TensorRT Conversion"]
    
    Configs --> YAML["YAML Configuration Files"]
    Tools --> Download["download_weights.py"]
    
    Src --> Wrappers["wrapper.py<br/>wrapper_trt.py"]
    Src --> Pipelines["pipelines/"]
    Src --> Models["models/"]
    Src --> Utils["utils/"]
    
    Weights --> PretrainedModels["Base Models<br/>PersonaLive Weights<br/>ONNX/TensorRT Engines"]
    
    Webcam --> Frontend["frontend/<br/>Svelte UI"]
    Webcam --> Backend["vid2vid.py<br/>vid2vid_trt.py"]
    
    Results --> Output["Generated Videos"]
```

**Sources:** [README.md:42-94](), [README.md:116-159]()

---

## Entry Points and Scripts

The repository provides three primary entry points at the root level, each serving a distinct operational mode:

| File | Purpose | Key Function | Configuration |
|------|---------|--------------|---------------|
| `inference_offline.py` | Batch video generation | `main(args)` | `personalive_offline.yaml` |
| `inference_online.py` | Real-time WebUI server | FastAPI app | `personalive_online.yaml` |
| `torch2trt.py` | Model optimization | TensorRT conversion | Internal config |
| `web_start.sh` | Frontend build | Node.js build script | N/A |

**Sources:** [inference_offline.py:1-268](), [README.md:96-113](), [README.md:149-153]()

---

## Configuration Directory

The `configs/prompts/` directory contains YAML configuration files that control inference behavior:

```mermaid
graph LR
    ConfigDir["configs/prompts/"]
    
    ConfigDir --> Offline["personalive_offline.yaml"]
    ConfigDir --> Online["personalive_online.yaml"]
    
    Offline --> OfflineParams["- stream_gen<br/>- reference_image<br/>- driving_video<br/>- test_cases"]
    Online --> OnlineParams["- acceleration mode<br/>- temporal_window_size<br/>- temporal_adaptive_step<br/>- server settings"]
```

These configurations specify model paths, inference parameters, temporal processing settings, and data sources. For complete parameter documentation, see [Configuration System](#7.1).

**Sources:** [inference_offline.py:31](), [inference_offline.py:49]()

---

## Source Code Organization (`src/`)

The `src/` directory contains all core implementation code, organized into logical subsystems:

### Directory Structure

```mermaid
graph TB
    SrcRoot["src/"]
    
    SrcRoot --> Wrappers["Model Wrappers"]
    SrcRoot --> Pipelines["pipelines/"]
    SrcRoot --> Models["models/"]
    SrcRoot --> Scheduler["scheduler/"]
    SrcRoot --> LivePortrait["liveportrait/"]
    SrcRoot --> Utils["utils/"]
    
    Wrappers --> WrapperPy["wrapper.py<br/>PersonaLive class"]
    Wrappers --> WrapperTRT["wrapper_trt.py<br/>PersonaLiveTRT class"]
    
    Pipelines --> P2V["pipeline_pose2vid.py<br/>Pose2VideoPipeline<br/>Pose2VideoPipeline_Stream"]
    Pipelines --> PipeUtils["utils.py"]
    
    Models --> UNet2D["unet_2d_condition.py<br/>UNet2DConditionModel"]
    Models --> UNet3D["unet_3d.py<br/>UNet3DConditionModel"]
    Models --> PoseG["pose_guider.py<br/>PoseGuider"]
    Models --> MotEnc["motion_encoder/<br/>MotEncoder"]
    Models --> RefAttn["mutual_self_attention.py<br/>ReferenceAttentionControl"]
    
    Scheduler --> DDIM["scheduler_ddim.py<br/>DDIMScheduler"]
    
    LivePortrait --> MotExt["motion_extractor.py<br/>MotionExtractor"]
    
    Utils --> UtilFuncs["util.py<br/>Helper Functions"]
```

**Sources:** [src/wrapper.py:1-406](), [src/pipelines/pipeline_pose2vid.py:1-963]()

---

## Key Modules and Their Roles

### Model Wrappers

The wrapper modules provide high-level interfaces for inference, managing model initialization, state, and processing loops:

```mermaid
graph LR
    UserCode["User Code/<br/>Application"]
    
    UserCode --> WrapperChoice{"Acceleration?"}
    
    WrapperChoice -->|"Standard"| Standard["wrapper.py<br/>PersonaLive"]
    WrapperChoice -->|"TensorRT"| TRT["wrapper_trt.py<br/>PersonaLiveTRT"]
    
    Standard --> Methods1["- __init__<br/>- fuse_reference<br/>- process_input<br/>- reset"]
    TRT --> Methods2["- __init__<br/>- fuse_reference<br/>- process_input<br/>- reset"]
    
    Standard --> Components1["PyTorch Models"]
    TRT --> Components2["TensorRT Engines<br/>+ Some PyTorch"]
```

| Class | File | Key Methods | Usage Context |
|-------|------|-------------|---------------|
| `PersonaLive` | `src/wrapper.py` | `fuse_reference()`, `process_input()` | Standard PyTorch inference |
| `PersonaLiveTRT` | `src/wrapper_trt.py` | `fuse_reference()`, `process_input()` | Optimized TensorRT inference |

Both wrappers maintain internal state including motion banks, history keyframes, and temporal windows for streaming generation.

**Sources:** [src/wrapper.py:29-406]()

### Pipeline Implementations

The `src/pipelines/` directory contains complete generation pipelines:

```mermaid
graph TB
    BasePipeline["Pose2VideoPipeline<br/>DiffusionPipeline"]
    StreamPipeline["Pose2VideoPipeline_Stream<br/>extends Pose2VideoPipeline"]
    
    BasePipeline --> Methods["- __call__<br/>- decode_latents<br/>- prepare_latents<br/>- interpolate_tensors<br/>- calculate_dis"]
    
    StreamPipeline --> StreamMethods["- __call__ (overridden)<br/>- decode_latents (optimized)<br/>- streaming logic"]
    
    BasePipeline --> UsedBy1["Offline Inference<br/>Full Video Generation"]
    StreamPipeline --> UsedBy2["Offline Inference<br/>stream_gen=True<br/>Memory-optimized"]
```

| Pipeline Class | Line Range | Memory Optimization | Use Case |
|----------------|------------|---------------------|----------|
| `Pose2VideoPipeline` | [src/pipelines/pipeline_pose2vid.py:38-700]() | Standard | Full video in memory |
| `Pose2VideoPipeline_Stream` | [src/pipelines/pipeline_pose2vid.py:701-963]() | Streaming decode | Long videos, 12GB VRAM |

**Sources:** [src/pipelines/pipeline_pose2vid.py:38-963](), [inference_offline.py:141-156]()

### Model Components

The `src/models/` directory contains neural network implementations:

```mermaid
graph TB
    ModelsDir["src/models/"]
    
    ModelsDir --> UNet2D["unet_2d_condition.py<br/>UNet2DConditionModel"]
    ModelsDir --> UNet3D["unet_3d.py<br/>UNet3DConditionModel"]
    ModelsDir --> PoseGuider["pose_guider.py<br/>PoseGuider"]
    ModelsDir --> MotionEnc["motion_encoder/<br/>MotEncoder"]
    ModelsDir --> RefAttn["mutual_self_attention.py<br/>ReferenceAttentionControl"]
    
    UNet2D --> Role1["Reference Feature<br/>Extraction"]
    UNet3D --> Role2["Video Generation<br/>Temporal Processing"]
    PoseGuider --> Role3["Pose Conditioning<br/>3D Keypoint Guidance"]
    MotionEnc --> Role4["Facial Motion<br/>Encoding"]
    RefAttn --> Role5["Attention Control<br/>Writer/Reader Pattern"]
```

Each component has a specific role in the generation pipeline. See [Model Components](#3.2) for detailed explanations.

**Sources:** [src/wrapper.py:55-110](), [inference_offline.py:61-83]()

### Support Modules

| Module | File | Key Contents | Purpose |
|--------|------|--------------|---------|
| Scheduler | `src/scheduler/scheduler_ddim.py` | `DDIMScheduler` class | 4-step denoising process |
| Motion Extractor | `src/liveportrait/motion_extractor.py` | `MotionExtractor` class | 3D keypoint extraction |
| Utilities | `src/utils/util.py` | Video I/O, keypoint rendering | Helper functions |

**Sources:** [src/utils/util.py:1-433](), [src/wrapper.py:120-123]()

---

## Model Weights Directory (`pretrained_weights/`)

The `pretrained_weights/` directory stores all model weights in a structured hierarchy:

```mermaid
graph TB
    WeightsRoot["pretrained_weights/"]
    
    WeightsRoot --> ONNX["onnx/"]
    WeightsRoot --> PL["personalive/"]
    WeightsRoot --> VAE["sd-vae-ft-mse/"]
    WeightsRoot --> Base["sd-image-variations-diffusers/"]
    WeightsRoot --> TRT["tensorrt/"]
    
    ONNX --> ONNXFiles["unet_opt/<br/>unet_opt.onnx<br/>unet_opt.onnx.data"]
    
    PL --> PLFiles["denoising_unet.pth<br/>motion_encoder.pth<br/>motion_extractor.pth<br/>pose_guider.pth<br/>reference_unet.pth<br/>temporal_module.pth"]
    
    VAE --> VAEFiles["diffusion_pytorch_model.bin<br/>config.json"]
    
    Base --> BaseFiles["image_encoder/<br/>unet/"]
    
    TRT --> TRTFiles["unet_work.engine"]
```

### Weight Organization

| Directory | Contents | Source | Usage |
|-----------|----------|--------|-------|
| `personalive/` | 6 PersonaLive-specific components | [huaichang/PersonaLive](https://huggingface.co/huaichang/PersonaLive) | Core animation models |
| `sd-vae-ft-mse/` | VAE encoder/decoder | [stabilityai/sd-vae-ft-mse](https://huggingface.co/stabilityai/sd-vae-ft-mse) | Latent space conversion |
| `sd-image-variations-diffusers/` | Base UNet + CLIP encoder | [lambdalabs/sd-image-variations-diffusers](https://huggingface.co/lambdalabs/sd-image-variations-diffusers) | Foundation models |
| `onnx/` | Optimized ONNX models | Generated by `torch2trt.py` | Intermediate format |
| `tensorrt/` | TensorRT engines | Built by `torch2trt.py` | Maximum performance |

**Sources:** [README.md:66-94](), [README.md:56-64]()

---

## Web Application Structure (`webcam/`)

The `webcam/` directory contains the complete web-based real-time interface:

```mermaid
graph TB
    WebcamRoot["webcam/"]
    
    WebcamRoot --> Frontend["frontend/"]
    WebcamRoot --> Backend["Backend Scripts"]
    WebcamRoot --> Utils["util.py"]
    
    Frontend --> SvelteApp["src/<br/>Svelte Application"]
    Frontend --> Components["lib/<br/>VideoInput.svelte<br/>ImageInput.svelte<br/>ImagePlayer.svelte"]
    Frontend --> Stores["stores.ts<br/>State Management"]
    
    Backend --> Vid2Vid["vid2vid.py<br/>Pipeline class"]
    Backend --> Vid2VidTRT["vid2vid_trt.py<br/>Pipeline class (TRT)"]
    
    Utils --> UtilFuncs["FramePusher<br/>Helper Functions"]
    
    SvelteApp --> Build["Build Output<br/>static/"]
```

### Key Components

| Component | Location | Type | Purpose |
|-----------|----------|------|---------|
| Svelte Frontend | `webcam/frontend/src/` | TypeScript/Svelte | User interface |
| Pipeline Classes | `webcam/vid2vid.py`, `vid2vid_trt.py` | Python | Multiprocess video generation |
| Connection Manager | `inference_online.py` | FastAPI | WebSocket/HTTP server |
| Frame Pusher | `webcam/util.py` | Python | Frame transmission logic |

The frontend is built using `web_start.sh` which installs Node.js dependencies and compiles the Svelte application. For detailed architecture, see [Web Interface](#5).

**Sources:** [README.md:116-158]()

---

## Code Organization Patterns

### Module Initialization Pattern

Model components follow a consistent initialization pattern:

```mermaid
graph LR
    Config["Load Config<br/>OmegaConf.load"]
    
    Config --> Init["Initialize Models"]
    Init --> Load["Load Weights<br/>torch.load"]
    Load --> Register["Register to Device<br/>.to(device, dtype)"]
    Register --> Ready["Model Ready"]
```

This pattern appears in:
- [inference_offline.py:46-126]() - Offline script initialization
- [src/wrapper.py:30-138]() - Wrapper class `__init__`

**Sources:** [inference_offline.py:46-157](), [src/wrapper.py:30-144]()

### Reference Attention Control Pattern

The codebase implements a writer/reader pattern for reference attention:

```mermaid
graph LR
    RefUNet["Reference UNet<br/>Feature Extraction"]
    
    RefUNet --> Writer["ReferenceAttentionControl<br/>mode='write'"]
    Writer --> Store["Store Features<br/>in Cache"]
    
    Store --> Reader["ReferenceAttentionControl<br/>mode='read'"]
    Reader --> DenUNet["Denoising UNet<br/>Uses Cached Features"]
    
    Update["Update Event"] -.-> Writer
    Update -.-> Reader
```

Implementation locations:
- Writer creation: [src/wrapper.py:96-102]()
- Reader creation: [src/wrapper.py:103-110]()
- Update mechanism: [src/wrapper.py:193]()

**Sources:** [src/wrapper.py:96-110](), [src/pipelines/pipeline_pose2vid.py:495-509]()

---

## Results and Output Structure

Generated videos are organized by date and configuration:

```
results/
├── YYYYMMDD--personalive_offline/
│   ├── concat_vid/
│   │   └── source_driving.mp4  (4-row grid)
│   └── split_vid/
│       └── source_driving.mp4  (output only)
```

The output structure is created by [inference_offline.py:159-168]().

**Sources:** [inference_offline.py:159-268]()

---

## Utility Functions

The `src/utils/util.py` module provides essential helper functions:

| Function | Purpose | Key Parameters |
|----------|---------|----------------|
| `save_videos_grid()` | Save video with grid layout | `n_rows`, `fps`, `crf`, `audio_source` |
| `draw_keypoints()` | Render 3D keypoints | `keypoints`, `height`, `width` |
| `get_boxes()` | Extract face bounding boxes | `keypoints` |
| `crop_face()` | Face cropping with MediaPipe | `image_pil`, `face_mesh` |
| `add_audio_to_video()` | Merge audio track | `video_path`, `audio_source_path` |

**Sources:** [src/utils/util.py:268-290](), [src/utils/util.py:337-397](), [src/utils/util.py:399-433]()

---

## Development Workflow

Understanding the structure supports common development tasks:

```mermaid
graph TB
    Task{"Development Task"}
    
    Task -->|"Add Model Component"| ModelsDir["Edit src/models/"]
    Task -->|"Modify Pipeline Logic"| PipelinesDir["Edit src/pipelines/"]
    Task -->|"Change UI"| FrontendDir["Edit webcam/frontend/"]
    Task -->|"Adjust Inference"| WrapperDir["Edit src/wrapper.py"]
    Task -->|"Add Configuration"| ConfigDir["Edit configs/prompts/"]
    
    ModelsDir --> Test1["Test with inference_offline.py"]
    PipelinesDir --> Test2["Test with inference_offline.py"]
    FrontendDir --> Build["Run web_start.sh"]
    WrapperDir --> Test3["Test with inference_online.py"]
    ConfigDir --> Test4["Test with both modes"]
```

**Sources:** [README.md:40-53](), [README.md:116-123]()

---

## Summary

The PersonaLive repository is organized into clear functional areas:

- **Entry points** at root level provide distinct operational modes
- **`src/`** contains modular, well-separated core implementations
- **`pretrained_weights/`** follows a structured hierarchy matching model organization
- **`webcam/`** encapsulates the complete web application
- **`configs/`** centralizes configuration management

This organization facilitates independent development of components, supports multiple inference modes, and enables progressive optimization strategies. For extending the system, see [Extending the System](#8.3).

---

# Page: Dependencies and Technology Stack

# Dependencies and Technology Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/demo_1.gif
- assets/demo_2.gif
- requirements_base.txt
- requirements_trt.txt
- torch2trt.py

</details>



## Purpose and Scope

This document provides comprehensive documentation of all dependencies used in PersonaLive, their purposes, version requirements, and how they integrate into the system. It covers the five major technology domains: deep learning framework, computer vision tools, model optimization stack, web infrastructure, and utilities.

For configuration of these components, see [Configuration Files Overview](#5.1). For deployment and runtime setup, see [Getting Started](#2).

---

## Dependency Categories Overview

PersonaLive's technology stack is organized into five functional domains, each serving a distinct purpose in the video generation pipeline:

**Dependency Category Breakdown**

```mermaid
graph TB
    subgraph DL["Deep Learning Stack<br/>requirements_base.txt"]
        torch["torch==2.1.0"]
        torchvision["torchvision==0.16.0"]
        diffusers["diffusers==0.27.0"]
        transformers["transformers==4.36.2"]
        accelerate["accelerate==1.12.0"]
        xformers["xformers==0.0.22.post7"]
        peft["peft==0.10.0"]
        einops["einops==0.8.1"]
    end
    
    subgraph CV["Computer Vision Stack<br/>requirements_base.txt"]
        opencv_contrib["opencv_contrib_python==4.11.0.86"]
        opencv_headless["opencv_python_headless==4.10.0.84"]
        mediapipe["mediapipe==0.10.11"]
        pillow["Pillow==11.3.0"]
        decord["decord==0.6.0"]
        av["av"]
        skimage["scikit-image==0.22.0"]
    end
    
    subgraph OPT["Optimization Stack<br/>requirements_trt.txt"]
        onnx["onnx==1.17.0"]
        onnx_gs["onnx_graphsurgeon==0.5.8"]
        onnx_simplifier["onnx_simplifier==0.4.36"]
        tensorrt["tensorrt==10.1.0"]
        polygraphy["polygraphy==0.49.26"]
        onnxruntime["onnxruntime==1.16.3"]
        pycuda["pycuda==2024.1.2"]
    end
    
    subgraph WEB["Web Stack<br/>requirements_base.txt"]
        fastapi["fastapi==0.117.1"]
        uvicorn["uvicorn[standard]"]
        starlette["starlette==0.48.0"]
        pydantic["pydantic==2.12.5"]
        multipart["python-multipart==0.0.20"]
    end
    
    subgraph UTIL["Configuration & Utilities"]
        hf_hub["huggingface-hub==0.25.1"]
        safetensors["safetensors==0.7.0"]
        omegaconf["omegaconf==2.3.0"]
        numpy["numpy==1.26.3"]
        tqdm["tqdm==4.67.1"]
        markdown2["markdown2==2.5.4"]
        colored["colored==2.3.1"]
    end
    
    torch --> diffusers
    torch --> transformers
    torch --> xformers
    torch --> accelerate
    torch --> onnx
    onnx --> onnxruntime
    onnx --> tensorrt
    tensorrt --> pycuda
```

**Sources:** [requirements_base.txt:1-27](), [requirements_trt.txt:1-7]()

---

## Deep Learning Stack

### Core Framework: PyTorch

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | 2.1.0 | Core deep learning framework, provides tensor operations and automatic differentiation |
| `torchvision` | 0.16.0 | Image transformations and pretrained models |
| `einops` | 0.8.1 | Tensor shape manipulation with explicit notation |

**PyTorch 2.1.0** serves as the foundation for all neural network operations. This version is specifically chosen for:
- Compatibility with CUDA 11.8/12.1 for GPU acceleration
- Stable support for custom UNet architectures
- Integration with the diffusers pipeline system

The framework is used throughout the codebase:
- [personalive/models/unet_2d_condition.py]() for custom UNet implementations
- [personalive/models/unet_3d.py]() for temporal video generation
- [personalive/pipelines/pipeline_pose2vid.py]() for the main inference pipeline

### Diffusion Models

| Package | Version | Purpose |
|---------|---------|---------|
| `diffusers` | 0.27.0 | Stable Diffusion pipeline infrastructure and schedulers |
| `transformers` | 4.36.2 | CLIP models for image encoding and text embeddings |
| `peft` | 0.10.0 | Parameter-efficient fine-tuning support |

**Diffusers 0.27.0** provides the foundational Stable Diffusion architecture:
- `DDIMScheduler` for noise scheduling with 4 inference steps ([torch2trt.py:75-78]())
- `AutoencoderKL` (VAE) for latent space encoding/decoding ([torch2trt.py:72]())
- `UNet2DConditionModel` as base for custom denoising UNet

**Transformers 4.36.2** supplies CLIP-based encoders:
- `CLIPImageProcessor` for preprocessing reference images
- `CLIPVisionModelWithProjection` for semantic image embeddings

Key model loading examples from [torch2trt.py:42-72]():
```python
vae = AutoencoderKL.from_pretrained(cfg.vae_model_path)
denoising_unet = UNet3DConditionModel.from_pretrained_2d(
    cfg.pretrained_base_model_path,
    subfolder="unet",
    unet_additional_kwargs=infer_config.unet_additional_kwargs,
)
```

### Optimization and Acceleration

| Package | Version | Purpose |
|---------|---------|---------|
| `accelerate` | 1.12.0 | Multi-GPU training and mixed precision inference |
| `xformers` | 0.0.22.post7 | Memory-efficient attention mechanisms |

**XFormers** provides critical memory optimizations:
- `memory_efficient_attention()` reduces VRAM usage by ~30%
- Enables processing of 512x512 frames within 12GB VRAM budget
- Used in attention layers of both reference and denoising UNets

**Accelerate** handles device management and mixed precision:
- Automatic FP16/BF16 conversion for inference
- Multi-GPU distribution for batch processing
- Used in [inference_offline.py]() for batch video generation

**Sources:** [requirements.txt:1-7,28,30-31]()

---

## Computer Vision Stack

### Image Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `opencv_contrib_python` | 4.11.0.86 | Advanced image operations and video I/O |
| `opencv_python_headless` | 4.10.0.84 | Headless OpenCV for server deployments |
| `Pillow` | 11.3.0 | Image loading, saving, and format conversion |
| `scikit-image` | 0.22.0 | Advanced image transformations |

**OpenCV (cv2)** serves as the primary image processing engine:
- Image resizing and cropping for face regions
- Video frame reading and writing
- Color space conversions (BGR ↔ RGB)

Used extensively in preprocessing:
- [personalive/utils/util.py]() for image format conversions
- [inference_offline.py]() for video I/O operations

**Pillow** handles image I/O and format support:
- Loading reference images from disk
- Converting between numpy arrays and PIL Images
- Saving generated video frames

### Face Detection and Landmarks

| Package | Version | Purpose |
|---------|---------|---------|
| `mediapipe` | 0.10.11 | Face mesh detection and 3D facial landmarks |

**MediaPipe** provides real-time face detection and landmark extraction:
- Extracts 3D facial keypoints from input frames
- Crops face regions with consistent bounding boxes
- Runs on both CPU and GPU for flexible deployment

The face detection is integrated into the motion extraction pipeline where MediaPipe's `FaceMesh` solution:
1. Detects faces in reference and driving frames
2. Extracts normalized 3D landmark coordinates
3. Computes bounding boxes for face cropping
4. Feeds keypoints to motion encoder and pose guider

### Video Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `decord` | 0.6.0 | Efficient video decoding with GPU acceleration |
| `av` | 11.0.0 | FFmpeg bindings for video encoding/decoding |

**Decord** provides high-performance video loading:
- Hardware-accelerated video decoding
- Random access to video frames without full decode
- Batch frame loading for temporal windows

**PyAV (av)** offers comprehensive video codec support:
- Writing generated frames to video files
- Supporting multiple output formats (MP4, AVI, etc.)
- Configurable encoding parameters for quality/size tradeoff

Both are used in [inference_offline.py]() for batch video processing where `decord.VideoReader` loads driving videos and PyAV encodes outputs.

```mermaid
graph LR
    subgraph Input["Input Processing"]
        RawVideo["Raw Video File"]
        RawImage["Reference Image"]
    end
    
    subgraph Detection["Face Detection"]
        MediaPipe["mediapipe.FaceMesh"]
        Landmarks["21 Facial Keypoints"]
    end
    
    subgraph Processing["Image Processing"]
        OpenCV["cv2 Functions"]
        Pillow["PIL.Image"]
        Decord["decord.VideoReader"]
    end
    
    subgraph Pipeline["PersonaLive Pipeline"]
        Preprocessing["Image Crop & Resize"]
        PoseExtraction["Pose Keypoint Array"]
    end
    
    RawVideo --> Decord
    RawImage --> Pillow
    Decord --> MediaPipe
    Pillow --> MediaPipe
    MediaPipe --> Landmarks
    Landmarks --> OpenCV
    OpenCV --> Preprocessing
    Preprocessing --> PoseExtraction
    PoseExtraction --> Pipeline
```

**Sources:** [requirements.txt:11,17-19,24,4-5]()

---

## Model Optimization Stack

### ONNX Ecosystem

| Package | Version | Purpose |
|---------|---------|---------|
| `onnx` | 1.17.0 | Framework-agnostic model representation |
| `onnx_graphsurgeon` | 0.5.8 | Graph manipulation and optimization |
| `onnx_simplifier` | 0.4.36 | Automatic graph simplification |
| `onnxruntime` | 1.16.3 | Cross-platform ONNX inference engine |

**ONNX** provides the intermediate representation for model optimization:
- Converts PyTorch models to platform-agnostic format
- Enables inspection and modification of model graphs
- Serves as input to TensorRT engine builder

**Model Conversion Pipeline (torch2trt.py)**

```mermaid
graph LR
    PyTorch["PyTorch Models<br/>src/models/"]
    UnetWork["unet_work<br/>torch2trt.py:80-87"]
    Export["export_onnx()<br/>torch2trt.py:93-103"]
    ONNX["ONNX File<br/>cfg.onnx_path"]
    Optimize["optimize_onnx()<br/>torch2trt.py:118-121"]
    OptONNX["Optimized ONNX<br/>cfg.onnx_opt_path"]
    Build["engine_from_network()<br/>torch2trt.py:123-128"]
    TRT["TensorRT Engine<br/>cfg.tensorrt_target_model"]
    
    PyTorch --> UnetWork
    UnetWork --> Export
    Export --> ONNX
    ONNX --> Optimize
    Optimize --> OptONNX
    OptONNX --> Build
    Build --> TRT
```

The conversion process is implemented in [torch2trt.py:89-131]() with key steps:
1. `export_onnx()` converts PyTorch to ONNX ([torch2trt.py:93-103]())
2. `optimize_onnx()` simplifies the graph ([torch2trt.py:118-121]())
3. `engine_from_network()` builds TensorRT engine ([torch2trt.py:123-128]())

**ONNX GraphSurgeon** is used for advanced graph transformations:
- Removing unused nodes and tensors
- Fusing operations for better performance
- Handling batch normalization layers via `handle_onnx_batch_norm()` ([torch2trt.py:13]())

**ONNX Runtime** provides fallback CPU/GPU inference when TensorRT is unavailable.

### TensorRT Acceleration

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorrt` | 10.1.0 | NVIDIA GPU inference optimization |
| `polygraphy` | 0.49.26 | TensorRT debugging and validation |
| `pycuda` | 2024.1.2 | Python bindings for CUDA operations |

**TensorRT 10.1.0** provides maximum GPU inference performance:
- Kernel fusion and graph optimization
- FP16 precision for ~2x speedup over PyTorch ([torch2trt.py:29]())
- Layer fusion reduces memory bandwidth
- Specialized kernels for attention operations

**TensorRT Engine Building Process**

```mermaid
graph TB
    subgraph Models["PyTorch Models"]
        PoseGuider["PoseGuider<br/>torch2trt.py:42-45"]
        MotionEncoder["MotEncoder<br/>torch2trt.py:47-51"]
        DenoisingUNet["UNet3DConditionModel<br/>torch2trt.py:53-70"]
        VAE["AutoencoderKL<br/>torch2trt.py:72-73"]
    end
    
    subgraph Wrapper["Model Wrapper"]
        UnetWork["unet_work<br/>framed_models.py"]
    end
    
    subgraph ONNX["ONNX Export"]
        ExportFunc["export_onnx()<br/>onnx_export.py"]
        OptFunc["optimize_onnx()<br/>onnx_export.py"]
    end
    
    subgraph TRT["TensorRT Build"]
        NetworkFunc["network_from_onnx_path()<br/>torch2trt.py:124"]
        EngineFunc["engine_from_network()<br/>torch2trt.py:123-128"]
        SaveFunc["save_engine()<br/>torch2trt.py:129"]
    end
    
    PoseGuider --> UnetWork
    MotionEncoder --> UnetWork
    DenoisingUNet --> UnetWork
    VAE --> UnetWork
    UnetWork --> ExportFunc
    ExportFunc --> OptFunc
    OptFunc --> NetworkFunc
    NetworkFunc --> EngineFunc
    EngineFunc --> SaveFunc
    SaveFunc --> TRTEngine["tensorrt_target_model<br/>.engine file"]
```

The conversion process in [torch2trt.py:80-131]() combines all model components into a single `unet_work` wrapper before conversion. Key configuration:
- FP16 precision enabled: `CreateConfig(fp16=True)` ([torch2trt.py:126]())
- Dynamic shape profiles: `model.get_dynamic_map()` ([torch2trt.py:108]())
- Native instance normalization: `OnnxParserFlag.NATIVE_INSTANCENORM` ([torch2trt.py:124]())

**Polygraphy** provides TensorRT utilities:
- `engine_from_network()` - builds optimized engine ([torch2trt.py:123]())
- `network_from_onnx_path()` - loads ONNX model ([torch2trt.py:124]())
- `save_engine()` - serializes engine to disk ([torch2trt.py:129]())

**PyCUDA** enables direct CUDA memory management:
- Zero-copy data transfer between host and device
- Pre-allocating buffers for inference
- Manual memory lifecycle control for reduced overhead

TensorRT engine usage is implemented in the `PersonaLiveTensorRT` wrapper class for runtime inference.

**Sources:** [requirements.txt:14-16,20-21,26,34]()

---

## Web Stack

### Backend Framework

| Package | Version | Purpose |
|---------|---------|---------|
| `fastapi` | 0.117.1 | Modern async web framework |
| `uvicorn` | 0.37.0 | ASGI server for serving FastAPI |
| `starlette` | 0.48.0 | ASGI toolkit (FastAPI dependency) |
| `pydantic` | 2.12.5 | Data validation and serialization |
| `python-multipart` | 0.0.20 | Multipart form data parsing |

**FastAPI** powers the real-time streaming interface:
- WebSocket endpoint for bidirectional frame streaming
- REST endpoints for configuration and reference image upload
- Automatic request validation via Pydantic models
- Native async/await support for concurrent connections

**Web Stack Architecture**

```mermaid
graph TB
    subgraph Frontend["Svelte Frontend<br/>webcam/frontend/"]
        PageSvelte["+page.svelte"]
        VideoInput["VideoInput.svelte"]
        ImageInput["ImageInput.svelte"]
        FramePusher["FramePusher"]
    end
    
    subgraph FastAPI["FastAPI Server<br/>inference_online.py"]
        App["app = FastAPI()"]
        WSRoute["@app.websocket('/api/ws/{user_id}')"]
        UploadRoute["@app.post('/api/upload_reference_image')"]
        SettingsRoute["@app.get('/api/settings')"]
        QueueRoute["@app.get('/api/queue')"]
    end
    
    subgraph Pipeline["Pipeline Process"]
        PipelineClass["Pipeline<br/>vid2vid.py / vid2vid_trt.py"]
        GenProcess["generate_process()<br/>daemon=True"]
        ModelWrapper["PersonaLive / PersonaLiveTensorRT"]
    end
    
    subgraph Queues["Multiprocessing Queues"]
        InputQ["input_queue: mp.Queue"]
        OutputQ["output_queue: mp.Queue"]
        RefQ["reference_queue: mp.Queue"]
    end
    
    FramePusher -->|WebSocket| WSRoute
    ImageInput -->|HTTP POST| UploadRoute
    PageSvelte -->|HTTP GET| SettingsRoute
    
    WSRoute --> InputQ
    UploadRoute --> RefQ
    InputQ --> GenProcess
    RefQ --> GenProcess
    GenProcess --> PipelineClass
    PipelineClass --> ModelWrapper
    ModelWrapper --> OutputQ
    OutputQ --> WSRoute
    WSRoute -->|WebSocket| PageSvelte
```

**Uvicorn** serves the ASGI application:
- Runs on port 7860 by default
- Command: `uvicorn[standard]` ([requirements_base.txt:24]())
- Handles WebSocket protocol upgrade
- Manages process lifecycle

**Pydantic 2.12.5** validates data structures:
- Request/response models for API endpoints
- Type validation for configuration parameters
- Automatic serialization/deserialization

**Starlette 0.48.0** provides the ASGI foundation:
- WebSocket connection handling
- Routing and middleware infrastructure
- Base for FastAPI framework

**python-multipart 0.0.20** handles file uploads:
- Parses multipart form data for reference images
- Enables binary image upload via HTTP POST

**Sources:** [requirements.txt:8,22,25,29,32-33]()

---

## Configuration and Utilities

### Model Hub Integration

| Package | Version | Purpose |
|---------|---------|---------|
| `huggingface-hub` | 0.25.1 | Model downloading and caching |
| `safetensors` | 0.7.0 | Secure model weight storage format |

**Hugging Face Hub** manages model downloads:
- Downloads base models (sd-image-variations-diffusers, sd-vae-ft-mse)
- Caches weights in `~/.cache/huggingface/`
- Provides `from_pretrained()` interface used in model loading

**SafeTensors** provides secure weight storage:
- Fast loading without pickle deserialization risks
- Zero-copy memory mapping for large models
- Used for PersonaLive model checkpoints (`.pth` files)

Model loading examples from [torch2trt.py:42-73]():
```python
# Load from local checkpoint with safetensors support
pose_guider_state_dict = torch.load(cfg.pose_guider_path, map_location="cpu")
pose_guider.load_state_dict(pose_guider_state_dict)

# Load from Hugging Face Hub
vae = AutoencoderKL.from_pretrained(cfg.vae_model_path)
denoising_unet = UNet3DConditionModel.from_pretrained_2d(
    cfg.pretrained_base_model_path,
    subfolder="unet",
)
```

### Configuration Management

| Package | Version | Purpose |
|---------|---------|---------|
| `omegaconf` | 2.3.0 | Hierarchical YAML configuration system |

**OmegaConf** provides the configuration infrastructure:
- Loads YAML files with nested structure
- Supports variable interpolation and merging
- Type-safe configuration access via `OmegaConf.to_container()`

Configuration loading pattern from [torch2trt.py:31-40]():
```python
cfg = OmegaConf.load('./configs/prompts/personalive_online.yaml')
onnx_path = cfg.onnx_path
onnx_opt_path = cfg.onnx_opt_path
tensorrt_target_model = cfg.tensorrt_target_model

infer_config = OmegaConf.load(cfg.inference_config)
sched_kwargs = OmegaConf.to_container(
    infer_config.noise_scheduler_kwargs
)
```

Configuration hierarchy:
- Main config files: `configs/prompts/personalive_offline.yaml`, `personalive_online.yaml`
- Referenced inference config via `cfg.inference_config` field
- Nested parameters accessed via dot notation

See page 7 for detailed parameter documentation.

### General Utilities

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 1.26.3 | Array operations and numerical computing |
| `tqdm` | 4.67.1 | Progress bars for long-running operations |
| `markdown2` | 2.5.4 | Markdown rendering for documentation |
| `colored` | 2.3.1 | Terminal output coloring for TensorRT logs |

**NumPy 1.26.3** handles all array operations:
- Pose keypoint arrays from MediaPipe
- Image data conversion between formats (uint8 ↔ float32)
- Batch processing of video frames
- Tensor shape manipulation

**tqdm** provides progress feedback:
- Video frame processing progress in offline mode
- Model conversion progress in TensorRT optimization
- Used for long-running operations

**colored** enhances terminal output:
- Used by TensorRT conversion scripts for status messages
- Part of requirements_trt.txt ([requirements_trt.txt:6]())

**Sources:** [requirements_base.txt:12,22,11](), [requirements_trt.txt:6]()

---

## Version Requirements and Compatibility

### Critical Version Constraints

| Component | Version | Rationale |
|-----------|---------|-----------|
| PyTorch | 2.1.0 | Required for diffusers 0.27.0 compatibility and CUDA 11.8/12.1 support |
| TensorRT | 10.1.0 | Provides latest optimizations for attention operations, requires CUDA 12.x |
| CUDA | 11.8 or 12.1 | PyTorch 2.1.0 compiled for these versions |
| XFormers | 0.0.22.post7 | Must match PyTorch 2.1.0 for attention implementation |
| Diffusers | 0.27.0 | Contains DDIMScheduler with 4-step inference support |

### GPU Requirements

The optimization stack has strict GPU requirements:

```mermaid
graph TB
    subgraph Hardware["Hardware Requirements"]
        GPU["NVIDIA GPU"]
        VRAM["12GB+ VRAM"]
        Compute["Compute Capability 7.0+"]
    end
    
    subgraph Runtime["Runtime Paths"]
        Offline["Offline Mode<br/>PyTorch Runtime"]
        Online["Online Mode<br/>TensorRT Runtime"]
    end
    
    subgraph Optimization["Optimization Requirements"]
        TRT["TensorRT 10.1.0"]
        CUDA["CUDA 12.x"]
        cuDNN["cuDNN 8.9+"]
    end
    
    GPU --> VRAM
    GPU --> Compute
    VRAM --> Online
    Compute --> Online
    GPU --> Offline
    
    Online --> TRT
    TRT --> CUDA
    CUDA --> cuDNN
    
    Offline -.->|optional GPU| GPU
```

**Offline Mode:**
- Can run on CPU or GPU
- PyTorch-only dependencies
- No TensorRT requirement
- Slower but more flexible

**Online Mode:**
- Requires NVIDIA GPU with 12GB+ VRAM
- TensorRT + CUDA + cuDNN required
- ~2x faster inference than PyTorch
- Limited to NVIDIA hardware

### Python Version

Python **3.10** is recommended:
- PyTorch 2.1.0 wheels available for Python 3.10
- TensorRT 10.1.0 official support for Python 3.10
- MediaPipe compatible with Python 3.8-3.11

**Sources:** [requirements.txt:1-35]()

---

## Dependency Installation

### Standard Installation

```bash
# Create conda environment
conda create -n personalive python=3.10
conda activate personalive

# Install PyTorch with CUDA 11.8
conda install pytorch==2.1.0 torchvision==0.16.0 pytorch-cuda=11.8 -c pytorch -c nvidia

# Install remaining dependencies
pip install -r requirements.txt
```

### TensorRT Installation (for Online Mode)

TensorRT requires additional setup:

1. **Install CUDA Toolkit 12.x:**
   ```bash
   # Ubuntu
   wget https://developer.download.nvidia.com/compute/cuda/repos/ubuntu2204/x86_64/cuda-ubuntu2204.pin
   sudo mv cuda-ubuntu2204.pin /etc/apt/preferences.d/cuda-repository-pin-600
   sudo apt-get update
   sudo apt-get -y install cuda-toolkit-12-1
   ```

2. **Install TensorRT:**
   ```bash
   pip install tensorrt==10.1.0
   ```

3. **Verify installation:**
   ```python
   import tensorrt as trt
   print(trt.__version__)  # Should print 10.1.0
   ```

### Troubleshooting Common Issues

| Issue | Solution |
|-------|----------|
| `ImportError: cannot import name 'IterableDataset'` | Downgrade PyTorch to 2.1.0 exactly |
| `TensorRT not found` | Ensure CUDA 12.x is installed and `LD_LIBRARY_PATH` includes CUDA libs |
| `XFormers build fails` | Install prebuilt wheel: `pip install xformers==0.0.22.post7 --index-url https://download.pytorch.org/whl/cu118` |
| `MediaPipe protobuf error` | Reinstall with `pip install mediapipe==0.10.11 --force-reinstall` |

**Sources:** [requirements.txt:1-35]()

---

## Technology Stack Summary

The following table maps each dependency to its primary use cases in the codebase:

| Dependency | Primary Usage Files | Purpose in System |
|------------|---------------------|-------------------|
| `torch` | All model files, pipelines | Core tensor operations, neural networks |
| `diffusers` | [personalive/pipelines/pipeline_pose2vid.py]() | Stable Diffusion infrastructure |
| `transformers` | [personalive/pipelines/pipeline_pose2vid.py]() | CLIP image encoding |
| `mediapipe` | [inference_offline.py](), [inference_online.py]() | Face detection and landmarks |
| `opencv-python` | [personalive/utils/util.py]() | Image/video I/O and processing |
| `onnx` | [personalive/utils/torch2trt.py]() | Model format conversion |
| `tensorrt` | [personalive/models/vid2vid_trt.py]() | GPU-optimized inference |
| `fastapi` | [inference_online.py]() | WebSocket server for streaming |
| `omegaconf` | [inference_offline.py](), [inference_online.py]() | YAML configuration loading |
| `xformers` | All UNet models | Memory-efficient attention |
| `safetensors` | Model loading functions | Secure weight storage |
| `decord` | [inference_offline.py]() | Video decoding |
| `accelerate` | [inference_offline.py]() | Multi-GPU and mixed precision |
| `pydantic` | [inference_online.py]() | Request/response validation |
| `numpy` | Throughout codebase | Array operations and data manipulation |

**Sources:** [requirements.txt:1-35]()

---

# Page: Extending the System

# Extending the System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_offline.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



This document provides guidelines for developers who want to modify, extend, or customize PersonaLive. It covers the main extension points in the codebase, patterns for adding custom components, and integration strategies.

For general project organization and structure, see [Project Structure](#8.1). For understanding the technology stack, see [Dependencies and Technology Stack](#8.2).

---

## Extension Points Overview

PersonaLive is designed with several key extension points that allow customization without requiring deep modifications to the core system. The architecture separates concerns into distinct layers:

```mermaid
graph TB
    subgraph "Extension Layers"
        ModelLayer["Model Component Layer<br/>Custom models"]
        PipelineLayer["Pipeline Layer<br/>Processing logic"]
        WrapperLayer["Wrapper Layer<br/>API interface"]
        InterfaceLayer["Interface Layer<br/>CLI/Web entry points"]
    end
    
    subgraph "Core Components"
        VAE["VAE<br/>AutoencoderKL"]
        UNet["UNet Models<br/>Reference + Denoising"]
        MotionEnc["Motion Encoder<br/>MotEncoder"]
        PoseGuide["Pose Guider<br/>PoseGuider"]
        PoseEnc["Motion Extractor<br/>MotionExtractor"]
    end
    
    subgraph "Extension Points"
        EP1["Custom Model<br/>Components"]
        EP2["Pipeline<br/>Modifications"]
        EP3["Wrapper<br/>Implementations"]
        EP4["Interface<br/>Extensions"]
    end
    
    ModelLayer --> EP1
    PipelineLayer --> EP2
    WrapperLayer --> EP3
    InterfaceLayer --> EP4
    
    EP1 --> VAE
    EP1 --> UNet
    EP1 --> MotionEnc
    EP1 --> PoseGuide
    EP1 --> PoseEnc
    
    EP2 --> ModelLayer
    EP3 --> PipelineLayer
    EP4 --> WrapperLayer
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:38-83](), [src/wrapper.py:29-138](), [inference_offline.py:46-158]()

---

## Model Component Extensions

### Adding Custom Model Components

The system loads models through standard PyTorch patterns. Each component can be replaced by implementing compatible interfaces:

| Component | Base Class/Type | Key Methods | Configuration |
|-----------|----------------|-------------|---------------|
| VAE | `AutoencoderKL` | `encode()`, `decode()` | `vae_model_path` in config |
| Reference UNet | `UNet2DConditionModel` | `forward()` | `pretrained_base_model_path` |
| Denoising UNet | `UNet3DConditionModel` | `forward()` | `denoising_unet_path` |
| Motion Encoder | `MotEncoder` | `forward()` | `motion_encoder_path` |
| Pose Guider | `PoseGuider` | `forward()` | `pose_guider_path` |
| Motion Extractor | `MotionExtractor` | `interpolate_kps_online()`, `get_kps()` | `pose_encoder_path` |
| Image Encoder | `CLIPVisionModelWithProjection` | Forward pass | `image_encoder_path` |

**Sources:** [src/wrapper.py:54-118](), [inference_offline.py:56-127]()

### Custom Model Integration Pattern

To add a custom model component:

```mermaid
graph LR
    subgraph "Step 1: Define Model"
        CustomModel["Custom Model Class<br/>extends nn.Module"]
    end
    
    subgraph "Step 2: Load Weights"
        Checkpoint["Load from .pth<br/>torch.load()"]
    end
    
    subgraph "Step 3: Register in Pipeline"
        Pipeline["Pipeline.__init__()<br/>register_modules()"]
    end
    
    subgraph "Step 4: Configure"
        Config["Add path to<br/>config YAML"]
    end
    
    CustomModel --> Checkpoint
    Checkpoint --> Pipeline
    Pipeline --> Config
```

**Example: Custom Motion Encoder**

1. **Define the model class** with compatible input/output signatures:
   - Input: `(batch, channels, time, height, width)` tensor
   - Output: Motion embeddings `(batch, time, channels)`

2. **Load in wrapper initialization** at [src/wrapper.py:60-63]():
   ```python
   self.motion_encoder = CustomMotEncoder().to(dtype=self.dtype, device=self.device)
   motion_encoder_state_dict = torch.load(cfg.custom_motion_encoder_path, map_location="cpu")
   self.motion_encoder.load_state_dict(motion_encoder_state_dict)
   ```

3. **Update configuration** to reference the new weights path.

**Sources:** [src/wrapper.py:60-68](), [src/pipelines/pipeline_pose2vid.py:41-72]()

### Custom Scheduler Integration

The system uses `DDIMScheduler` by default but supports any Diffusers-compatible scheduler:

**Scheduler Extension Points:**
- Timestep scheduling: [src/wrapper.py:120-122]()
- Step function: Called during denoising at [src/wrapper.py:370-372]()
- Noise addition: Used in latent initialization at [src/wrapper.py:204-206]()

To add a custom scheduler:

1. Create a scheduler compatible with the Diffusers `SchedulerMixin` interface
2. Implement `set_timesteps()`, `step()`, and `add_noise()` methods
3. Load it at initialization: [src/wrapper.py:120]()
4. Ensure it supports the `set_step_length()` method used at [src/wrapper.py:122]()

**Sources:** [src/wrapper.py:120-122](), [src/scheduler/scheduler_ddim.py:1]()

---

## Pipeline Modifications

### Understanding Pipeline Architecture

The pipeline system has two main implementations with shared base functionality:

```mermaid
graph TB
    subgraph "Pipeline Hierarchy"
        Base["Pose2VideoPipeline<br/>Base implementation"]
        Stream["Pose2VideoPipeline_Stream<br/>Memory-optimized variant"]
    end
    
    subgraph "Key Methods to Override"
        Init["__init__()<br/>Component registration"]
        Call["__call__()<br/>Main inference loop"]
        Decode["decode_latents()<br/>VAE decoding"]
        Prepare["prepare_latents()<br/>Noise initialization"]
        CalcDis["calculate_dis()<br/>Motion bank management"]
    end
    
    Base --> Stream
    
    Base --> Init
    Base --> Call
    Base --> Decode
    Base --> Prepare
    Base --> CalcDis
    
    Stream --> Decode
    Stream --> Call
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:38-699](), [src/pipelines/pipeline_pose2vid.py:701-962]()

### Custom Pipeline Implementation

To create a custom pipeline:

**1. Inherit from Base Pipeline:**
[src/pipelines/pipeline_pose2vid.py:701-731]() shows the streaming variant pattern:

```python
class CustomPipeline(Pose2VideoPipeline):
    def __init__(self, vae, image_encoder, reference_unet, denoising_unet, 
                 motion_encoder, pose_encoder, pose_guider, scheduler):
        super().__init__(vae, image_encoder, reference_unet, denoising_unet,
                        motion_encoder, pose_encoder, pose_guider, scheduler)
        # Add custom initialization
```

**2. Override Key Methods:**

| Method | Purpose | Override Location |
|--------|---------|------------------|
| `__call__()` | Main inference loop | [src/pipelines/pipeline_pose2vid.py:440-699]() |
| `decode_latents()` | VAE decoding strategy | [src/pipelines/pipeline_pose2vid.py:128-140]() |
| `prepare_latents()` | Noise initialization | [src/pipelines/pipeline_pose2vid.py:185-219]() |
| `calculate_dis()` | Motion bank logic | [src/pipelines/pipeline_pose2vid.py:414-437]() |

**3. Modify Temporal Processing:**

The temporal windowing mechanism operates at [src/pipelines/pipeline_pose2vid.py:601-680](). Key parameters:
- `temporal_window_size`: Frames processed per step (default 4)
- `temporal_adaptive_step`: Number of overlapping windows (default 4)
- Window iteration: [src/pipelines/pipeline_pose2vid.py:601]()

**Sources:** [src/pipelines/pipeline_pose2vid.py:38-962]()

### Custom Denoising Strategy

The denoising loop structure at [src/pipelines/pipeline_pose2vid.py:629-665]():

```mermaid
graph TB
    subgraph "Denoising Loop Structure"
        WindowLoop["Window Loop<br/>Line 601-680"]
        StepLoop["Denoising Steps<br/>Line 629-665"]
        UNetCall["UNet Forward<br/>Line 636-645"]
        SchedulerStep["Scheduler Step<br/>Line 657-660"]
        LatentUpdate["Latent Update<br/>Line 662-665"]
    end
    
    WindowLoop --> StepLoop
    StepLoop --> UNetCall
    UNetCall --> SchedulerStep
    SchedulerStep --> LatentUpdate
    
    LatentUpdate -->|Next step| StepLoop
    StepLoop -->|Next window| WindowLoop
```

**Extension points:**
- Number of inference steps: Configurable via `num_inference_steps` parameter
- Timestep schedule: Set at [src/pipelines/pipeline_pose2vid.py:472-473]()
- Guidance scale: Applied at [src/pipelines/pipeline_pose2vid.py:648-651]()
- Latent prediction: Modified at [src/pipelines/pipeline_pose2vid.py:662-665]()

**Sources:** [src/pipelines/pipeline_pose2vid.py:601-680]()

---

## Wrapper Customization

### PersonaLive Wrapper Architecture

The `PersonaLive` class provides a high-level API for the inference system:

```mermaid
graph TB
    subgraph "PersonaLive Wrapper"
        Init["__init__()<br/>Model loading & setup"]
        Reset["reset()<br/>State management"]
        FuseRef["fuse_reference()<br/>Reference processing"]
        ProcessInput["process_input()<br/>Frame inference"]
    end
    
    subgraph "Internal State"
        FirstFrame["first_frame flag"]
        MotionBank["motion_bank<br/>History features"]
        Piles["Deques for buffers<br/>latents/pose/motion"]
        KpsCache["kps_ref, kps_frame1<br/>Keypoint cache"]
    end
    
    Init --> Reset
    Reset --> FirstFrame
    Reset --> MotionBank
    Reset --> Piles
    
    FuseRef --> Init
    ProcessInput --> FirstFrame
    ProcessInput --> MotionBank
    ProcessInput --> Piles
    ProcessInput --> KpsCache
```

**Sources:** [src/wrapper.py:29-406]()

### Creating Custom Wrappers

To implement a custom wrapper with different behavior:

**1. State Management Pattern:**

The wrapper maintains frame-by-frame state using deques at [src/wrapper.py:145-154]():
- `latents_pile`: Sliding window of latent representations
- `pose_pile`: Pose guidance features
- `motion_pile`: Motion encoder outputs
- `motion_bank`: History keyframes for reference attention updates

**2. First Frame Handling:**

Special initialization logic at [src/wrapper.py:286-320]():
- Keypoint interpolation between reference and first driving frame
- Motion feature interpolation for temporal smoothness
- Initial latent buffer population

**3. Streaming Frame Processing:**

The `process_input()` method at [src/wrapper.py:276-406]() implements the per-frame logic:

| Step | Code Location | Purpose |
|------|---------------|---------|
| Pose extraction | [src/wrapper.py:283-296]() | Extract 3D keypoints from driving frame |
| Face cropping | [src/wrapper.py:293-328]() | Extract facial regions for motion encoding |
| Motion encoding | [src/wrapper.py:309-328]() | Compute motion features |
| Pose guidance | [src/wrapper.py:330-338]() | Generate pose conditioning |
| Denoising | [src/wrapper.py:345-379]() | UNet inference with temporal window |
| Motion bank update | [src/wrapper.py:349-390]() | Add history keyframes if needed |
| VAE decoding | [src/wrapper.py:399-404]() | Generate output frame |

**4. Custom History Keyframe Logic:**

The motion bank mechanism at [src/wrapper.py:349-390]() can be customized:
- Distance calculation: [src/wrapper.py:253-274]()
- Threshold tuning: Default 17.0 at [src/wrapper.py:351]()
- Maximum keyframes: Limited to 3 at [src/wrapper.py:380]()

**Sources:** [src/wrapper.py:29-406]()

### Wrapper Extension Example

To create a wrapper with custom preprocessing:

```python
class CustomPersonaLive(PersonaLive):
    def __init__(self, args, device=None):
        super().__init__(args, device)
        # Add custom components
        self.custom_preprocessor = CustomPreprocessor()
    
    @torch.no_grad()
    def process_input(self, images):
        # Custom preprocessing
        images = self.custom_preprocessor(images)
        
        # Call parent implementation
        return super().process_input(images)
    
    def calculate_dis(self, A, B, threshold=10.):
        # Custom motion bank logic
        # Implement custom distance metric
        return custom_distance_calculation(A, B, threshold)
```

**Integration points:**
- Load in online inference: [inference_online.py:1]() (via `vid2vid.py`)
- Configure via YAML: Add custom parameters to config files

**Sources:** [src/wrapper.py:29-406]()

---

## Inference Mode Extensions

### Adding Custom Inference Scripts

The system provides two main entry points that can serve as templates:

**Offline Inference Pattern** ([inference_offline.py:46-268]()):

```mermaid
graph LR
    Args["parse_args()<br/>CLI arguments"]
    LoadConfig["OmegaConf.load()<br/>Load config"]
    InitModels["Initialize models<br/>Lines 56-127"]
    CreatePipeline["Instantiate pipeline<br/>Lines 146-157"]
    ProcessVideos["Loop over test cases<br/>Lines 179-265"]
    
    Args --> LoadConfig
    LoadConfig --> InitModels
    InitModels --> CreatePipeline
    CreatePipeline --> ProcessVideos
```

**Online Inference Pattern** (referenced in web system):
- FastAPI server setup
- WebSocket communication
- Asynchronous frame processing
- See [Web Interface](#5) documentation for details

**Sources:** [inference_offline.py:29-268]()

### Custom Acceleration Strategies

To add a new acceleration method beyond xformers and TensorRT:

**1. Model Optimization Hook:**

Add xformers enablement at [src/wrapper.py:156-158]():
```python
def enable_xformers_memory_efficient_attention(self):
    self.reference_unet.enable_xformers_memory_efficient_attention()
    self.denoising_unet.enable_xformers_memory_efficient_attention()
```

Pattern for custom optimization:
```python
def enable_custom_acceleration(self):
    # Apply custom optimizations to UNets
    self.reference_unet = optimize_model(self.reference_unet)
    self.denoising_unet = optimize_model(self.denoising_unet)
```

**2. Add Configuration Options:**

Extend the config YAML with new acceleration parameters:
```yaml
acceleration:
  method: "custom"  # "none", "xformers", "tensorrt", "custom"
  custom_params:
    optimization_level: 2
```

**3. Conditional Loading:**

Add logic similar to [inference_offline.py:128-136]():
```python
if args.use_custom_acceleration:
    pipe.enable_custom_acceleration()
```

**Sources:** [src/wrapper.py:156-158](), [inference_offline.py:128-136]()

---

## Utility Function Extensions

### Adding Custom Video Processing

The utility module at [src/utils/util.py:1]() provides video I/O functions that can be extended:

**Video Saving Extensions:**

| Function | Purpose | Extension Point |
|----------|---------|----------------|
| `save_videos_from_pil()` | PIL list to video | [src/utils/util.py:206-266]() |
| `save_videos_grid()` | Grid layout video | [src/utils/util.py:268-290]() |
| `add_audio_to_video()` | Audio merging | [src/utils/util.py:117-203]() |

To add custom video formats:

1. Extend `save_videos_from_pil()` to support new codecs
2. Add codec parameters to config
3. Handle format in conditional at [src/utils/util.py:224-261]()

**Custom Keypoint Visualization:**

The `draw_keypoints()` function at [src/utils/util.py:337-371]() can be modified:
- Change selected keypoints: [src/utils/util.py:348]()
- Modify colors: [src/utils/util.py:338-346]()
- Adjust radius: [src/utils/util.py:358]()

**Sources:** [src/utils/util.py:206-398]()

### Custom Face Cropping Strategies

The face cropping logic at [src/utils/util.py:399-414]() and [src/wrapper.py:212-232]() can be customized:

**Bounding Box Calculation:**

Modify `get_boxes()` at [src/utils/util.py:373-397]() to change:
- Face region selection: Keypoint indices at [src/utils/util.py:374]()
- Box scaling: Scale factor at [src/utils/util.py:388]()
- Side ratio adjustments: [src/utils/util.py:390-393]()

**Integration Pattern:**
```python
def custom_crop_face(self, image_tensor, boxes):
    # Custom cropping logic
    left, top, right, bottom = custom_box_calculation(boxes)
    face_patch = image_tensor[:, top:bottom, left:right]
    return F.interpolate(face_patch, size=(224, 224), mode="bilinear")
```

Replace in wrapper at [src/wrapper.py:221-232]()

**Sources:** [src/utils/util.py:373-433](), [src/wrapper.py:212-232]()

---

## Configuration Extensions

### Adding Custom Configuration Parameters

The system uses OmegaConf for hierarchical configuration. To add custom parameters:

**1. Configuration Loading Pattern:**

At [src/wrapper.py:31]() and [inference_offline.py:49]():
```python
cfg = OmegaConf.load(args.config_path)
```

**2. Access Pattern:**

Direct attribute access:
```python
self.custom_param = cfg.custom_param
```

**3. Nested Configuration:**

For complex extensions:
```yaml
custom_module:
  enabled: true
  param1: value1
  param2: value2
```

Access with:
```python
if cfg.custom_module.enabled:
    custom_value = cfg.custom_module.param1
```

**4. Runtime Overrides:**

Command-line override support:
```bash
python inference_offline.py --config config.yaml custom_param=new_value
```

**Sources:** [src/wrapper.py:31](), [inference_offline.py:29-44]()

### Configuration File Structure

Extend existing config files (e.g., `configs/prompts/personalive_offline.yaml`) with custom sections:

| Section | Purpose | Example Parameters |
|---------|---------|-------------------|
| Model paths | Weight locations | `custom_model_path`, `custom_encoder_path` |
| Inference params | Processing settings | `custom_window_size`, `custom_threshold` |
| Data params | I/O settings | `custom_output_format`, `custom_fps` |
| Acceleration | Optimization flags | `custom_acceleration_enabled` |

**Sources:** [inference_offline.py:31-49]()

---

## Integration Patterns

### Multi-GPU Support

To extend the system for multi-GPU inference:

**1. Device Mapping:**

Use the device mapper at [src/wrapper.py:26-27]():
```python
def map_device(device_or_str):
    return device_or_str if isinstance(device_or_str, torch.device) else torch.device(device_or_str)
```

**2. Model Distribution:**

Distribute models across GPUs:
```python
self.reference_unet = self.reference_unet.to(torch.device("cuda:0"))
self.denoising_unet = self.denoising_unet.to(torch.device("cuda:1"))
```

**3. Latent Transfer:**

Handle cross-GPU tensor transfers in processing loop at [src/wrapper.py:353-379]()

**Sources:** [src/wrapper.py:26-35]()

### Custom Latent Manipulation

To add latent space manipulation (e.g., style transfer, editing):

**Injection Points:**

| Location | Purpose | Latent Shape |
|----------|---------|--------------|
| [src/wrapper.py:340-343]() | Initial latents | `(1, 4, window_size, H/8, W/8)` |
| [src/wrapper.py:370-378]() | Post-denoising | Same as above |
| [src/wrapper.py:399-401]() | Pre-decode | Same as above |

**Manipulation Pattern:**
```python
# In process_input(), after line 378
latents_model_input = self.custom_latent_manipulation(
    latents_model_input, 
    manipulation_params
)
```

**Sources:** [src/wrapper.py:340-401]()

### Batch Processing Extensions

To process multiple streams simultaneously:

**1. Increase Batch Size:**

Set in config and wrapper initialization at [src/wrapper.py:127]():
```python
self.batch_size = cfg.batch_size  # Increase from 1
```

**2. Modify State Management:**

Update deque structures to handle multiple streams:
```python
self.latents_pile = {stream_id: deque([]) for stream_id in stream_ids}
```

**3. Per-Stream Processing:**

Iterate over streams in `process_input()`:
```python
for stream_id, images in batch_images.items():
    result = self.process_single_stream(stream_id, images)
```

**Sources:** [src/wrapper.py:127](), [src/wrapper.py:150-152]()

---

## Testing Custom Extensions

### Unit Testing Pattern

Create tests following this structure:

```python
import torch
from src.wrapper import PersonaLive
from PIL import Image

class TestCustomExtension:
    def test_custom_model_loading(self):
        args = MockArgs(config_path="config.yaml")
        wrapper = CustomPersonaLive(args)
        assert wrapper.custom_component is not None
    
    def test_custom_processing(self):
        wrapper = CustomPersonaLive(args)
        ref_image = Image.open("reference.jpg")
        wrapper.fuse_reference(ref_image)
        
        test_frame = torch.randn(1, 3, 512, 512)
        output = wrapper.process_input(test_frame)
        assert output.shape[0] == 4  # temporal_window_size
```

**Sources:** [src/wrapper.py:29-406]()

### Integration Testing

Test custom components with full pipeline:

1. Create test config YAML
2. Prepare test reference image and driving video
3. Run inference script with custom components
4. Verify output video format and quality

**Test Script Pattern:**
```python
python inference_offline.py \
    --config configs/custom_config.yaml \
    --reference_image test_ref.jpg \
    --driving_video test_drive.mp4 \
    --name custom_test
```

**Sources:** [inference_offline.py:29-268]()

---

## Best Practices

### Memory Management

1. **Clear cache after model loading:** Use `torch.cuda.empty_cache()` at [src/wrapper.py:138]()
2. **Delete state dicts:** Release memory after loading weights at [src/wrapper.py:58-94]()
3. **Use `@torch.no_grad()`:** Disable gradients for inference at [src/wrapper.py:169]()

### State Management

1. **Reset between sessions:** Call `reset()` method at [src/wrapper.py:145-154]()
2. **Clear attention controls:** Clean up reference attention at [src/wrapper.py:153-154]()
3. **Initialize before processing:** Always call `fuse_reference()` before `process_input()`

### Configuration Management

1. **Centralize parameters:** Put all tunable values in config YAML
2. **Validate on load:** Check required parameters exist
3. **Document defaults:** Comment config files with sensible defaults

**Sources:** [src/wrapper.py:138-158](), [inference_offline.py:46-157]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- assets/demo_1.gif
- assets/demo_2.gif
- torch2trt.py

</details>



This page provides solutions to common issues encountered when setting up and running PersonaLive. It covers installation problems, runtime errors, performance issues, and hardware-specific compatibility concerns. For general setup instructions, see [Getting Started](#2). For configuration options that may affect behavior, see [Configuration](#7).

---

## Common Issue Categories

The following diagram maps common symptoms to their likely root causes and resolution paths:

```mermaid
graph TD
    Start["Issue Encountered"]
    
    Start --> InstallPhase{"During Installation?"}
    Start --> WeightPhase{"During Weight Download?"}
    Start --> ConversionPhase{"During TensorRT Conversion?"}
    Start --> RuntimePhase{"During Inference?"}
    Start --> PerfPhase{"Performance/Quality Issue?"}
    
    InstallPhase --> DepsIssue["Dependency Conflicts"]
    InstallPhase --> PyCUDAIssue["PyCUDA Build Failure"]
    InstallPhase --> NodeIssue["Node.js/Frontend Build"]
    
    WeightPhase --> HFTimeout["HuggingFace Timeout"]
    WeightPhase --> MissingWeights["Missing Files"]
    
    ConversionPhase --> OOMConversion["Out of Memory"]
    ConversionPhase --> TRTVersion["TensorRT Version"]
    ConversionPhase --> DeviceSpecific["Device-Specific Build"]
    
    RuntimePhase --> OOMRuntime["CUDA Out of Memory"]
    RuntimePhase --> XFormersError["xformers Crash"]
    RuntimePhase --> ModelLoadError["Model Load Error"]
    RuntimePhase --> WebSocketError["WebSocket Connection"]
    
    PerfPhase --> HighLatency["High Latency"]
    PerfPhase --> PoorQuality["Poor Output Quality"]
    PerfPhase --> GPUUtil["Low GPU Utilization"]
```

**Sources:** [README.md:109-147](), [README.md:160-163]()

---

## Installation Issues

### Dependency Conflicts

**Symptom:** Package version conflicts during `pip install -r requirements_base.txt` or `requirements_trt.txt`.

**Common Causes:**
- Existing conda environment with incompatible packages
- Python version mismatch (PersonaLive requires Python 3.10)
- Conflicting PyTorch/CUDA versions

**Solutions:**

1. **Create fresh conda environment:**
   ```bash
   conda create -n personalive python=3.10 -y
   conda activate personalive
   ```

2. **Install base dependencies first:**
   ```bash
   pip install -r requirements_base.txt
   ```

3. **For TensorRT, install PyCUDA separately if needed** (see next section).

**Sources:** [README.md:42-53]()

---

### PyCUDA Build Failure

**Symptom:** Error message "Failed to build wheel for pycuda" during TensorRT dependency installation.

**Root Cause:** PyCUDA requires compilation, which may fail on systems without proper build tools.

**Solution:**

Install PyCUDA via conda instead of pip:

```bash
# Install PyCUDA from conda-forge
conda install -c conda-forge pycuda "numpy<2.0"

# Edit requirements_trt.txt and comment out or remove the line:
# pycuda==2024.1.2

# Then install remaining TensorRT dependencies
pip install -r requirements_trt.txt
```

**Verification:**
```bash
python -c "import pycuda; print('PyCUDA installed successfully')"
```

**Sources:** [README.md:134-146]()

---

### Node.js and Frontend Build Issues

**Symptom:** Frontend fails to build when running `web_start.sh`.

**Common Causes:**
- Node.js version < 18
- npm cache corruption
- Missing frontend dependencies

**Solutions:**

1. **Verify Node.js version:**
   ```bash
   node --version  # Should be 18.x or higher
   ```

2. **Install Node.js 18+ if needed:**
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.1/install.sh | bash
   nvm install 18
   nvm use 18
   ```

3. **Clean and rebuild frontend:**
   ```bash
   cd webcam/frontend
   rm -rf node_modules package-lock.json
   npm install
   npm run build
   ```

**Sources:** [README.md:116-123]()

---

## Weight Download Issues

### HuggingFace Connection Timeout

**Symptom:** `download_weights.py` hangs or times out when downloading from HuggingFace Hub.

**Solutions:**

1. **Use alternative download source:**
   - Google Drive: [README.md:64]()
   - Baidu Netdisk: [README.md:64]()
   - ModelScope: [README.md:64]()

2. **Manual download and placement:**
   - Download weights from alternative source
   - Extract to `pretrained_weights/` directory
   - Verify structure matches [README.md:66-94]()

3. **Configure HuggingFace cache (for automated download):**
   ```bash
   export HF_HOME=/path/to/large/storage
   export HF_HUB_ENABLE_HF_TRANSFER=1
   python tools/download_weights.py
   ```

**Sources:** [README.md:55-65]()

---

### Missing or Corrupted Weight Files

**Symptom:** Model load errors referencing missing `.pth`, `.bin`, or `.json` files.

The following diagram shows the expected directory structure and key files that must be present:

```mermaid
graph TB
    Root["pretrained_weights/"]
    
    Root --> SD["sd-image-variations-diffusers/"]
    Root --> VAE["sd-vae-ft-mse/"]
    Root --> PL["personalive/"]
    Root --> ONNX["onnx/"]
    Root --> TRT["tensorrt/"]
    
    SD --> SD_UNet["unet/<br/>diffusion_pytorch_model.bin<br/>config.json"]
    SD --> SD_ImgEnc["image_encoder/<br/>pytorch_model.bin<br/>config.json"]
    SD --> SD_Index["model_index.json"]
    
    VAE --> VAE_Model["diffusion_pytorch_model.bin"]
    VAE --> VAE_Config["config.json"]
    
    PL --> PL_DenUNet["denoising_unet.pth"]
    PL --> PL_MotEnc["motion_encoder.pth"]
    PL --> PL_MotExt["motion_extractor.pth"]
    PL --> PL_PoseG["pose_guider.pth"]
    PL --> PL_RefUNet["reference_unet.pth"]
    PL --> PL_TempMod["temporal_module.pth"]
    
    ONNX --> ONNX_Opt["unet_opt/<br/>unet_opt.onnx<br/>unet_opt.onnx.data"]
    
    TRT --> TRT_Engine["unet_work.engine"]
```

**Verification Script:**
```bash
python -c "
import os
required_files = [
    'pretrained_weights/personalive/denoising_unet.pth',
    'pretrained_weights/personalive/motion_encoder.pth',
    'pretrained_weights/personalive/motion_extractor.pth',
    'pretrained_weights/personalive/pose_guider.pth',
    'pretrained_weights/personalive/reference_unet.pth',
    'pretrained_weights/personalive/temporal_module.pth',
    'pretrained_weights/sd-vae-ft-mse/diffusion_pytorch_model.bin',
    'pretrained_weights/sd-image-variations-diffusers/unet/diffusion_pytorch_model.bin',
]
for f in required_files:
    if not os.path.exists(f):
        print(f'MISSING: {f}')
    else:
        print(f'OK: {f}')
"
```

**Sources:** [README.md:66-94]()

---

## TensorRT Conversion Issues

### Out of Memory During Conversion

**Symptom:** `torch2trt.py` crashes with CUDA out of memory error.

**Root Cause:** TensorRT engine building requires significant temporary GPU memory (typically 8-12GB).

**Solutions:**

1. **Close all other GPU processes:**
   ```bash
   nvidia-smi  # Check for other processes
   # Kill unnecessary processes using GPU
   ```

2. **Reduce batch size in conversion script:**
   - Edit [torch2trt.py:23]() to use smaller batch size (already set to 1)
   - Reduce `height` and `width` at [torch2trt.py:24-25]() if needed

3. **Use streaming strategy for inference instead:**
   - Skip TensorRT conversion
   - Use `--acceleration xformers` instead of `tensorrt`

**Sources:** [torch2trt.py:1-131](), [README.md:126-133]()

---

### TensorRT Version Compatibility

**Symptom:** Engine build fails with version mismatch errors or runtime crashes with "Incompatible engine" messages.

**Root Cause:** TensorRT engines are device-specific and version-specific. The provided pre-built engine may not work on your system.

**Critical Note:** PersonaLive strongly recommends ALL users rebuild TensorRT engines locally, even if a pre-built engine is provided.

**Solution:**

```bash
# Ensure TensorRT dependencies are installed
pip install -r requirements_trt.txt

# Rebuild engine (takes ~20 minutes)
python torch2trt.py
```

The script will:
1. Load PyTorch models
2. Export to ONNX format at `pretrained_weights/onnx/unet_opt/`
3. Optimize ONNX model
4. Build TensorRT engine at `pretrained_weights/tensorrt/unet_work.engine`

**Verification:**
```bash
# Check engine was created
ls -lh pretrained_weights/tensorrt/unet_work.engine
```

**Sources:** [README.md:147](), [torch2trt.py:1-131]()

---

### Windows-Specific TensorRT Issues

**Symptom:** TensorRT conversion fails on Windows with various errors.

**Community Resources:**

The PersonaLive community has documented Windows-specific TensorRT setup in [this GitHub discussion](https://github.com/GVCLab/PersonaLive/issues/8).

**Known Workarounds:**
- Some Windows users report better success with WSL2 (Windows Subsystem for Linux)
- Others have successfully built engines natively on Windows with appropriate Visual Studio build tools

**Sources:** [README.md:171]()

---

## Runtime Issues - Offline Inference

### CUDA Out of Memory (Offline)

**Symptom:** `inference_offline.py` crashes with "CUDA out of memory" error.

**Memory Requirements:**
- Standard pipeline: ~14-16GB VRAM
- Streaming pipeline: ~12GB VRAM

The following diagram shows how memory usage differs between pipelines:

```mermaid
graph LR
    subgraph "Standard Pipeline"
        Std_Full["Full Video Buffer<br/>~14-16GB VRAM"]
    end
    
    subgraph "Streaming Pipeline"
        Str_Window["Sliding Window<br/>~12GB VRAM"]
    end
    
    Config["personalive_offline.yaml"]
    
    Config -->|"stream_gen: False"| Std_Full
    Config -->|"stream_gen: True"| Str_Window
```

**Solutions:**

1. **Enable streaming generation strategy:**
   ```bash
   python inference_offline.py --stream_gen True
   ```
   This enables the streaming strategy which processes video in chunks rather than loading the entire sequence into memory.

2. **Enable xformers memory-efficient attention:**
   ```bash
   python inference_offline.py --use_xformers True --stream_gen True
   ```

3. **Reduce video length:**
   ```bash
   python inference_offline.py -L 50  # Generate only 50 frames instead of 100
   ```

4. **Close other GPU processes:**
   ```bash
   nvidia-smi
   # Kill unnecessary processes
   ```

**Sources:** [README.md:96-108](), [README.md:21]()

---

### xformers Crash (RTX 50-Series)

**Symptom:** Immediate crash or CUDA error when running offline inference with xformers enabled.

**Root Cause:** xformers is not yet fully compatible with RTX 50-Series (Blackwell architecture) GPUs.

**Solution:**

Disable xformers:
```bash
python inference_offline.py --use_xformers False
```

**Note:** Disabling xformers may increase memory usage slightly but should work on Blackwell GPUs.

**Future:** This is expected to be resolved in future xformers updates.

**Sources:** [README.md:109-113]()

---

### Model Load Errors (Offline)

**Symptom:** Errors loading model state dicts, missing keys, or size mismatches.

**Diagnostic Steps:**

1. **Verify all weights are present** (see Weight Download Issues section above)

2. **Check configuration file paths:**
   - Open `configs/prompts/personalive_offline.yaml`
   - Verify all paths point to existing files
   - Common paths to check:
     - `pretrained_base_model_path`
     - `vae_model_path`
     - `denoising_unet_path`
     - `motion_encoder_path`
     - `pose_guider_path`
     - `reference_unet_path`
     - `temporal_module_path`

3. **Test with default reference image/video:**
   ```bash
   python inference_offline.py
   # Should use default samples from configs
   ```

**Sources:** Configuration files in `configs/prompts/`

---

## Runtime Issues - Online Inference

### WebSocket Connection Failures

**Symptom:** Frontend cannot connect to backend, or connection drops immediately.

**Common Causes:**
- Backend server not running
- Port conflict (default: 7860)
- Firewall blocking connections
- Browser CORS issues

**Diagnostic Procedure:**

```mermaid
graph TD
    Start["WebSocket Connection Failed"]
    
    Start --> CheckServer{"Is inference_online.py<br/>running?"}
    CheckServer -->|No| StartServer["Start server:<br/>python inference_online.py"]
    CheckServer -->|Yes| CheckPort
    
    CheckPort{"Port 7860<br/>accessible?"}
    CheckPort -->|No| ChangePort["Use --port flag<br/>or kill conflicting process"]
    CheckPort -->|Yes| CheckBrowser
    
    CheckBrowser{"Try different URL"}
    CheckBrowser --> TryLocalhost["Try http://localhost:7860<br/>instead of 0.0.0.0"]
    CheckBrowser --> TryIP["Try http://127.0.0.1:7860"]
    
    TryLocalhost --> CheckLogs
    TryIP --> CheckLogs
    
    CheckLogs["Check server logs<br/>for error messages"]
```

**Solutions:**

1. **Verify server is running:**
   ```bash
   python inference_online.py --acceleration xformers
   # Look for message: "Application startup complete"
   # Should see: "Uvicorn running on http://0.0.0.0:7860"
   ```

2. **Check port availability:**
   ```bash
   netstat -an | grep 7860  # Linux/Mac
   # Or
   netstat -ano | findstr 7860  # Windows
   ```

3. **Try alternative URLs:**
   - `http://localhost:7860`
   - `http://127.0.0.1:7860`
   - `http://0.0.0.0:7860`

4. **Change port if needed:**
   ```bash
   python inference_online.py --port 8080
   ```

**Sources:** [README.md:149-159]()

---

### Reference Image Fusion Required

**Symptom:** Animation doesn't start or shows error: "No reference image set".

**Root Cause:** WebUI requires reference image to be uploaded and fused before animation can begin.

**Required Workflow:**

```mermaid
graph LR
    Upload["1. Upload Image"] --> Fuse["2. Fuse Reference"]
    Fuse --> Start["3. Start Animation"]
    Start --> Enjoy["4. Enjoy! 🎉"]
    
    style Upload fill:#fff
    style Fuse fill:#fff
    style Start fill:#fff
    style Enjoy fill:#fff
```

**Solution:**

Follow the exact workflow shown in the WebUI:
1. Click "Upload Image" and select a portrait image
2. Click "Fuse Reference" button and wait for completion
3. Click "Start Animation" to begin webcam streaming

**Note:** You must repeat step 2 (Fuse Reference) each time you upload a new reference image.

**Sources:** [README.md:155-159]()

---

### High Latency in WebUI

**Symptom:** Significant delay between webcam input and animated output.

**Root Cause:** Inference speed slower than input frame rate.

**Performance Factors:**

| Factor | Impact | Solution |
|--------|--------|----------|
| GPU Compute Power | High | Upgrade GPU or reduce resolution |
| Acceleration Mode | High | Use TensorRT (~2x speedup) |
| Driving FPS | Medium | Lower FPS in WebUI settings |
| Queue Multiplier | Low | Adjust in `webcam/util.py` |

**Solutions (in order of effectiveness):**

1. **Use TensorRT acceleration:**
   ```bash
   python torch2trt.py  # Build engine first
   python inference_online.py --acceleration tensorrt
   ```
   Expected speedup: ~2x faster inference

2. **Lower driving FPS in WebUI:**
   - Adjust "Driving FPS" slider in web interface
   - Recommended: 15-20 FPS for most systems
   - Lower FPS = less compute load

3. **Adjust queue multiplier:**
   - Edit [webcam/util.py:73]()
   - Increase multiplier: `num_frames_needed * 4` or higher
   - Higher multiplier = more buffering = smoother output at cost of increased latency

4. **Use xformers if not on RTX 50-series:**
   ```bash
   python inference_online.py --acceleration xformers
   ```

**Diagnostic Commands:**
```bash
# Monitor GPU utilization
nvidia-smi -l 1

# Check for GPU bottleneck
# If GPU utilization < 90%, issue is likely elsewhere
# If GPU utilization ~100%, GPU is bottleneck
```

**Sources:** [README.md:160-163]()

---

## Hardware-Specific Issues

### RTX 50-Series (Blackwell) Compatibility

**Known Issues:**
1. xformers incompatibility (causes crashes)
2. Some CUDA operations may behave differently

**Workarounds:**

| Mode | Command |
|------|---------|
| Offline Inference | `python inference_offline.py --use_xformers False` |
| Online Inference | `python inference_online.py --acceleration none` |

**Community Resources:**

A detailed Windows + RTX 50-Series setup guide is available in [GitHub Issue #10](https://github.com/GVCLab/PersonaLive/issues/10#issuecomment-3662785532) (thanks to @dknos).

**Expected Timeline:** xformers compatibility should improve as the library is updated for Blackwell architecture.

**Sources:** [README.md:109-113](), [README.md:169]()

---

### Insufficient VRAM

**Symptom:** System crashes, freezes, or displays "CUDA out of memory" errors.

**Minimum Requirements:**
- Offline inference: 12GB VRAM (with streaming)
- Online inference: 12GB VRAM
- TensorRT conversion: 8-12GB VRAM temporary memory

**Memory Optimization Strategy:**

```mermaid
graph TD
    Start["VRAM Issues"]
    
    Start --> Mode{"Which mode?"}
    
    Mode -->|Offline| Offline_Stream["Enable --stream_gen True"]
    Mode -->|Online| Online_Accel["Use --acceleration xformers"]
    Mode -->|Conversion| Conv_Close["Close other GPU processes"]
    
    Offline_Stream --> Offline_XF["Also use --use_xformers True"]
    Offline_XF --> Offline_Short["Reduce -L parameter"]
    
    Online_Accel --> Online_FPS["Lower Driving FPS in UI"]
    
    Conv_Close --> Conv_Monitor["Monitor with nvidia-smi"]
```

**If still insufficient:**
- Consider using a GPU with more VRAM
- Run inference on cloud GPU instance (Google Colab, RunPod, etc.)
- Skip TensorRT conversion and use standard PyTorch inference

**Sources:** System architecture diagrams

---

## Platform-Specific Issues

### Windows Setup

**Common Issues:**
- Path separators (use forward slashes `/` in configs)
- Line endings in shell scripts
- TensorRT build tool requirements

**Community Resources:**

Windows users have documented their setup experience extensively:
- TensorRT on Windows: [GitHub Issue #8](https://github.com/GVCLab/PersonaLive/issues/8)
- Windows + RTX 50-Series: [GitHub Issue #10](https://github.com/GVCLab/PersonaLive/issues/10#issuecomment-3662785532)

**General Windows Tips:**
1. Use Anaconda Prompt or PowerShell (not CMD)
2. Ensure Visual Studio Build Tools are installed for compilation
3. Some users report better success with WSL2

**Sources:** [README.md:169-171]()

---

## Output Quality Issues

### Poor Animation Quality

**Symptom:** Output looks blurry, has artifacts, or doesn't match reference image well.

**Diagnostic Checklist:**

1. **Verify reference image quality:**
   - Use high-resolution portrait images
   - Ensure face is clearly visible and well-lit
   - Avoid extreme angles or occlusions

2. **Check driving video quality:**
   - For offline: Use good quality driving video
   - For online: Ensure good webcam lighting
   - Face should be clearly visible and centered

3. **TensorRT quality trade-off:**
   - TensorRT optimization may cause slight quality degradation
   - If quality is critical, use standard PyTorch inference:
     ```bash
     python inference_online.py --acceleration none
     # or
     python inference_online.py --acceleration xformers
     ```

**Sources:** [README.md:126]()

---

## Debugging Tools and Logs

### Enabling Verbose Logging

Add debug output to track down issues:

```bash
# Set Python logging to DEBUG level
export PYTHONUNBUFFERED=1

# Run with verbose output
python inference_offline.py 2>&1 | tee inference.log
```

### GPU Monitoring

Monitor GPU usage during inference:

```bash
# Real-time monitoring
nvidia-smi -l 1

# Log to file
nvidia-smi --query-gpu=timestamp,utilization.gpu,utilization.memory,memory.used,memory.total --format=csv -l 1 > gpu_log.csv
```

### Common Error Messages

| Error Message | Likely Cause | Solution |
|---------------|--------------|----------|
| `CUDA out of memory` | Insufficient VRAM | Enable streaming, reduce batch size, close other processes |
| `Failed to build wheel for pycuda` | Missing build tools | Install via conda (see PyCUDA section) |
| `cannot import name 'xformers'` | xformers not installed | Install: `pip install xformers` |
| `Incompatible engine` | TensorRT version mismatch | Rebuild engine: `python torch2trt.py` |
| `No such file or directory: pretrained_weights/...` | Missing weights | Download weights (see Weight Download section) |
| `WebSocket connection failed` | Server not running or port blocked | Check server status, try different URL |

**Sources:** [README.md:1-255](), [torch2trt.py:1-131]()

---

## Getting Help

If you encounter an issue not covered here:

1. **Check existing GitHub Issues:** https://github.com/GVCLab/PersonaLive/issues
2. **Review Community Contributions:** [README.md:165-175]()
3. **Open a new issue** with:
   - Complete error message and stack trace
   - Output of `nvidia-smi`
   - Python version: `python --version`
   - PyTorch version: `python -c "import torch; print(torch.__version__)"`
   - Command used and full log output
   - System information (OS, GPU model, driver version)

**Community Contributors:**
- @dknos: Windows + RTX 50-Series guide
- @MaraScott, @Jeremy8776: TensorRT on Windows
- @okdalto: ComfyUI support
- @suruoxi: Weight download script
- @andchir: Audio merging functionality

**Sources:** [README.md:165-175]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- inference_offline.py
- inference_online.py
- src/pipelines/pipeline_pose2vid.py
- src/utils/util.py
- src/wrapper.py

</details>



This page provides technical documentation for the key classes, methods, and interfaces in PersonaLive. It serves as a reference for developers integrating PersonaLive into applications, extending the codebase, or working with the inference system programmatically.

For configuration parameters and YAML structures, see [Configuration](#5). For usage examples and getting started guides, see [Quick Start Guide](#2.3).

---

## Core Pipeline API

### Pose2VideoPipeline

The `Pose2VideoPipeline` class is the primary interface for video generation. It orchestrates all neural network components and implements the diffusion-based generation loop.

**Class Definition**

```python
class Pose2VideoPipeline(DiffusionPipeline)
```

[src/pipelines/pipeline_pose2vid.py:38]()

**Constructor Parameters**

| Parameter | Type | Description |
|-----------|------|-------------|
| `vae` | `AutoencoderKL` | Variational autoencoder for latent encoding/decoding |
| `image_encoder` | `CLIPVisionModelWithProjection` | CLIP model for reference image encoding |
| `reference_unet` | `UNet2DConditionModel` | Reference UNet for appearance feature extraction |
| `denoising_unet` | `UNet3DConditionModel` | Main 3D UNet for video generation |
| `motion_encoder` | `MotEncoder` | Encoder for face motion features |
| `pose_encoder` | `MotionExtractor` | Extractor for 21-point pose keypoints |
| `pose_guider` | `PoseGuider` | Network for pose conditioning |
| `scheduler` | `DDIMScheduler` | Diffusion noise scheduler |

[src/pipelines/pipeline_pose2vid.py:41-72]()

**Primary Method: `__call__`**

The main inference method generates video from reference images and driving motion.

```python
def __call__(
    self,
    tgt_images,                    # List[PIL.Image]: Driving video frames
    ref_image,                     # PIL.Image: Reference portrait
    face_images,                   # List[PIL.Image]: Cropped driving faces
    ref_face_image,                # PIL.Image: Cropped reference face
    width,                         # int: Output width
    height,                        # int: Output height
    video_length,                  # int: Number of frames (must be divisible by temporal_window_size)
    num_inference_steps,           # int: Denoising steps (must be divisible by temporal_adaptive_step)
    guidance_scale,                # float: Classifier-free guidance strength
    eta: float = 0.0,
    generator: Optional[torch.Generator] = None,
    output_type: str = "tensor",
    return_dict: bool = True,
    temporal_window_size = 4,      # int: Window size for temporal processing
    temporal_adaptive_step = 4,    # int: Step size for window advancement
    temporal_kv_cache = True,      # bool: Enable KV caching for attention
    init_latents = None,
    **kwargs,
) -> Pose2VideoPipelineOutput
```

[src/pipelines/pipeline_pose2vid.py:440-461]()

**Return Type**

```python
@dataclass
class Pose2VideoPipelineOutput(BaseOutput):
    videos: Union[torch.Tensor, np.ndarray]  # Shape: (B, C, F, H, W)
```

[src/pipelines/pipeline_pose2vid.py:33-35]()

**Key Methods**

| Method | Signature | Description |
|--------|-----------|-------------|
| `decode_latents` | `(latents, decode_chunk_size=16) -> np.ndarray` | Decodes latent tensors to video frames |
| `prepare_latents` | `(batch_size, num_channels, width, height, video_length, dtype, device, generator, latents=None) -> torch.Tensor` | Initializes noise latents for generation |
| `enable_vae_slicing` | `() -> None` | Enables VAE slicing for memory efficiency |
| `interpolate_tensors` | `(a, b, num) -> torch.Tensor` | Linear interpolation between tensor pairs |

[src/pipelines/pipeline_pose2vid.py:128-140, 185-219, 84-88, 396-412]()

```mermaid
graph TB
    subgraph "Pipeline Initialization"
        Init["Pose2VideoPipeline.__init__()"]
        VAE["vae: AutoencoderKL"]
        RefUNet["reference_unet: UNet2DConditionModel"]
        DenUNet["denoising_unet: UNet3DConditionModel"]
        MotEnc["motion_encoder: MotEncoder"]
        PoseEnc["pose_encoder: MotionExtractor"]
        PoseGuide["pose_guider: PoseGuider"]
        ImageEnc["image_encoder: CLIPVisionModelWithProjection"]
        Sched["scheduler: DDIMScheduler"]
    end
    
    subgraph "Inference Flow"
        Call["__call__(tgt_images, ref_image, face_images, ...)"]
        PrepLatents["prepare_latents()"]
        ClipEncode["CLIP encoding: image_encoder()"]
        RefWrite["reference_unet() - write mode"]
        DenLoop["Denoising loop: denoising_unet()"]
        Decode["decode_latents()"]
        Output["Pose2VideoPipelineOutput"]
    end
    
    Init --> VAE
    Init --> RefUNet
    Init --> DenUNet
    Init --> MotEnc
    Init --> PoseEnc
    Init --> PoseGuide
    Init --> ImageEnc
    Init --> Sched
    
    Call --> PrepLatents
    Call --> ClipEncode
    ClipEncode --> RefWrite
    RefWrite --> DenLoop
    DenLoop --> Decode
    Decode --> Output
    
    VAE --> Decode
    RefUNet --> RefWrite
    DenUNet --> DenLoop
    Sched --> DenLoop
```

**Sources:** [src/pipelines/pipeline_pose2vid.py:38-72, 440-699]()

---

## Web API Endpoints

The online inference server exposes a FastAPI application with WebSocket and HTTP endpoints.

### FastAPI Application Structure

```python
class App:
    def __init__(self, config: Args, pipeline: Pipeline):
        self.app = FastAPI()
        self.conn_manager = ConnectionManager()
        self.pipeline = pipeline
```

[inference_online.py:39-50]()

### WebSocket Endpoint

**Route:** `/api/ws/{user_id}`

**Protocol:** WebSocket with binary frame streaming

```python
@app.websocket("/api/ws/{user_id}")
async def websocket_endpoint(user_id: uuid.UUID, websocket: WebSocket):
    # Connection lifecycle managed by ConnectionManager
    await conn_manager.connect(user_id, websocket, max_queue_size)
```

[inference_online.py:61-73]()

**Message Types**

| Direction | Format | Purpose |
|-----------|--------|---------|
| Client → Server | JSON text | Control messages: `{"status": "pause"}` or `{"status": "resume"}` |
| Client → Server | Binary bytes | Input image frames (raw image data) |
| Server → Client | Binary bytes | Output video frames (MJPEG encoded) |
| Server → Client | JSON text | Status messages: `{"status": "send_frame"}` |

[inference_online.py:99-119, 157-177]()

### HTTP Endpoints

#### GET `/api/queue`

Returns current queue size.

**Response:**
```json
{
  "queue_size": 1
}
```

[inference_online.py:199-202]()

#### GET `/api/settings`

Returns pipeline configuration and schema information.

**Response:**
```json
{
  "info": {},
  "input_params": {},
  "max_queue_size": 10,
  "page_content": "..."
}
```

[inference_online.py:204-219]()

#### POST `/api/upload_reference_image`

Uploads a reference portrait image.

**Request:** `multipart/form-data` with `ref_image` file

**Response:**
```json
{
  "status": "ok"
}
```

[inference_online.py:221-230]()

```mermaid
graph LR
    subgraph "Client"
        Browser["Browser/Frontend"]
        WSClient["WebSocket Client"]
        HTTPClient["HTTP Client"]
    end
    
    subgraph "FastAPI Server [inference_online.py]"
        WSEndpoint["/api/ws/{user_id}"]
        QueueEndpoint["/api/queue"]
        SettingsEndpoint["/api/settings"]
        UploadEndpoint["/api/upload_reference_image"]
        ConnMgr["ConnectionManager"]
    end
    
    subgraph "Processing Pipeline"
        Pipeline["Pipeline (vid2vid_trt.py)"]
        InputQueue["input_queue"]
        OutputQueue["output_queue"]
        RefQueue["reference_queue"]
    end
    
    Browser --> WSClient
    Browser --> HTTPClient
    
    WSClient -->|"Binary frames"| WSEndpoint
    HTTPClient -->|"GET"| QueueEndpoint
    HTTPClient -->|"GET"| SettingsEndpoint
    HTTPClient -->|"POST"| UploadEndpoint
    
    WSEndpoint --> ConnMgr
    UploadEndpoint --> Pipeline
    
    ConnMgr --> InputQueue
    ConnMgr --> RefQueue
    OutputQueue --> ConnMgr
    ConnMgr -->|"Binary frames"| WSClient
    
    Pipeline --> OutputQueue
    InputQueue --> Pipeline
    RefQueue --> Pipeline
```

**Sources:** [inference_online.py:39-230, 61-178, 199-230]()

---

## Model Component APIs

### Reference UNet

**Type:** `UNet2DConditionModel`

**Purpose:** Extracts appearance features from reference image in write mode for attention control.

**Initialization:**
```python
reference_unet = UNet2DConditionModel.from_pretrained(
    pretrained_base_model_path,
    subfolder="unet"
)
```

[inference_offline.py:57-60]()

**Usage Pattern:**
```python
reference_control_writer = ReferenceAttentionControl(
    self.reference_unet,
    do_classifier_free_guidance=True,
    mode="write",
    batch_size=1,
    fusion_blocks="full"
)
# Forward pass writes attention features
reference_unet(ref_image_latents, timestep, encoder_hidden_states)
```

[src/pipelines/pipeline_pose2vid.py:495-501, 593-598]()

### Denoising UNet

**Type:** `UNet3DConditionModel`

**Purpose:** Main generator network performing iterative denoising in latent space.

**Initialization:**
```python
denoising_unet = UNet3DConditionModel.from_pretrained_2d(
    pretrained_base_model_path,
    "",
    subfolder="unet",
    unet_additional_kwargs=unet_additional_kwargs
)
# Load temporal module separately
denoising_unet.load_state_dict(
    torch.load(temporal_module_path),
    strict=False  # Adds temporal parameters to 2D UNet
)
```

[inference_offline.py:61-66, 109-115]()

**Forward Signature:**
```python
def forward(
    sample,                        # torch.Tensor: Noisy latents
    timestep,                      # torch.Tensor: Current timestep
    encoder_hidden_states,         # List[torch.Tensor]: [CLIP embeds, motion embeds]
    pose_cond_fea,                 # torch.Tensor: Pose conditioning features
    return_dict=False
) -> torch.Tensor                  # Predicted noise
```

[src/pipelines/pipeline_pose2vid.py:636-645]()

### Motion Encoder

**Type:** `MotEncoder`

**Purpose:** Encodes face motion features from cropped face sequences.

**Forward Signature:**
```python
def forward(
    face_tensor  # torch.Tensor: Shape (B, C, T, H, W), cropped faces
) -> torch.Tensor  # Shape (B, T, C), motion embeddings
```

**Usage:**
```python
motion_encoder = MotEncoder().to(dtype=dtype, device=device)
motion_encoder.load_state_dict(torch.load(motion_encoder_path))
motion_hidden_states = motion_encoder(face_cond_tensor)  # (B, F, C)
```

[inference_offline.py:68, 95-101]()
[src/pipelines/pipeline_pose2vid.py:569-572]()

### Pose Guider

**Type:** `PoseGuider`

**Purpose:** Processes 21-point keypoint images into conditioning features.

**Forward Signature:**
```python
def forward(
    keypoints  # torch.Tensor: Shape (B, C, F, H, W), keypoint heatmaps
) -> torch.Tensor  # Shape (B, C, F, H, W), pose features
```

**Usage:**
```python
pose_guider = PoseGuider().to(device=device, dtype=dtype)
pose_guider.load_state_dict(torch.load(pose_guider_path))
pose_feas = pose_guider(keypoints)
```

[inference_offline.py:69, 102-108]()
[src/pipelines/pipeline_pose2vid.py:554-557]()

### Motion Extractor (Pose Encoder)

**Type:** `MotionExtractor`

**Purpose:** Extracts 21 facial keypoints from input images.

**Method:**
```python
def interpolate_kps(
    ref_image,      # torch.Tensor: Reference image
    tgt_images,     # torch.Tensor: Target images
    num_interp      # int: Number of interpolation frames
) -> torch.Tensor   # Shape (T, 21, 2), keypoint trajectories
```

[src/pipelines/pipeline_pose2vid.py:548]()

### VAE (Variational Autoencoder)

**Type:** `AutoencoderKL`

**Purpose:** Encodes images to latent space and decodes latents to pixels.

**Key Methods:**

| Method | Input Shape | Output Shape | Purpose |
|--------|-------------|--------------|---------|
| `encode` | `(B*F, C, H, W)` | `(B*F, 4, H/8, W/8)` | Image → latent encoding |
| `decode` | `(B*F, 4, H/8, W/8)` | `(B*F, C, H, W)` | Latent → image decoding |

**Scaling Factor:** `0.18215` (applied during encoding, reversed during decoding)

[src/pipelines/pipeline_pose2vid.py:521-522, 130]()
[inference_offline.py:52]()

```mermaid
graph TB
    subgraph "Model Component Initialization Pattern"
        Config["OmegaConf.load(config_path)"]
        
        VAEInit["AutoencoderKL.from_pretrained(vae_path)"]
        RefInit["UNet2DConditionModel.from_pretrained(base_model, subfolder='unet')"]
        DenInit["UNet3DConditionModel.from_pretrained_2d(base_model, unet_additional_kwargs)"]
        MotEncInit["MotEncoder()"]
        PoseGInit["PoseGuider()"]
        PoseEncInit["MotionExtractor(num_kp=21)"]
        CLIPInit["CLIPVisionModelWithProjection.from_pretrained(image_encoder_path)"]
        
        LoadRef["ref_unet.load_state_dict(torch.load(reference_unet_path))"]
        LoadDen["den_unet.load_state_dict(torch.load(denoising_unet_path), strict=False)"]
        LoadTemp["den_unet.load_state_dict(torch.load(temporal_module_path), strict=False)"]
        LoadMot["motion_encoder.load_state_dict(torch.load(motion_encoder_path))"]
        LoadPoseG["pose_guider.load_state_dict(torch.load(pose_guider_path))"]
        LoadPoseE["pose_encoder.load_state_dict(torch.load(motion_extractor_path))"]
    end
    
    Config --> VAEInit
    Config --> RefInit
    Config --> DenInit
    Config --> MotEncInit
    Config --> PoseGInit
    Config --> PoseEncInit
    Config --> CLIPInit
    
    RefInit --> LoadRef
    DenInit --> LoadDen
    LoadDen --> LoadTemp
    MotEncInit --> LoadMot
    PoseGInit --> LoadPoseG
    PoseEncInit --> LoadPoseE
```

**Sources:** [inference_offline.py:52-122](), [src/pipelines/pipeline_pose2vid.py:41-72]()

---

## TensorRT Optimization API

### Conversion Workflow

The `torch2trt.py` script provides a three-stage conversion pipeline from PyTorch to TensorRT.

**Stage 1: ONNX Export**

```python
export_onnx(
    model,                          # torch.nn.Module: Framed model wrapper
    onnx_path,                      # str: Output path for .onnx file
    opt_image_height,               # int: Optimization target height
    opt_image_width,                # int: Optimization target width
    opt_batch_size,                 # int: Batch size
    onnx_opset=17,                  # int: ONNX opset version
    auto_cast=True,                 # bool: Use mixed precision
    dtype=torch.float16,
    device=torch.device("cuda:0")
)
```

[torch2trt.py:93-103]()

**Stage 2: ONNX Optimization**

```python
optimize_onnx(
    onnx_path,                      # str: Input ONNX model path
    onnx_opt_path                   # str: Output optimized ONNX path
)
```

[torch2trt.py:118-121]()

**Stage 3: TensorRT Engine Build**

```python
engine = engine_from_network(
    network_from_onnx_path(
        onnx_opt_path,
        flags=[trt.OnnxParserFlag.NATIVE_INSTANCENORM]
    ),
    config=CreateConfig(
        fp16=True,                  # Enable FP16 precision
        refittable=False,           # Engine cannot be refitted
        profiles=[dynamic_shape_profile]
    )
)
save_engine(engine, path=tensorrt_target_model)
```

[torch2trt.py:123-129]()

**Dynamic Shape Profile**

The model accepts dynamic shapes for real-time streaming:

```python
profile = model.get_dynamic_map(batch_size, height, width)
# Returns optimization profiles for variable input dimensions
```

[torch2trt.py:108]()

**Model Components Converted:**

1. **pose_guider** - Pose conditioning network
2. **motion_encoder** - Face motion feature extractor
3. **denoising_unet** - Main 3D diffusion UNet
4. **vae.decoder** - Latent-to-pixel decoder
5. **scheduler** - DDIM noise scheduler operations

All components are wrapped in `unet_work` framed model for unified inference.

[torch2trt.py:42-87]()

```mermaid
graph LR
    subgraph "PyTorch Models"
        PTModels["pose_guider.pth<br/>motion_encoder.pth<br/>denoising_unet.pth<br/>temporal_module.pth<br/>vae"]
    end
    
    subgraph "torch2trt.py Conversion"
        Frame["unet_work(pose_guider, motion_encoder, denoising_unet, vae, scheduler)"]
        Export["export_onnx()"]
        ONNX["model.onnx"]
        Optimize["optimize_onnx()"]
        ONNXOpt["model_opt.onnx"]
        Build["engine_from_network() + CreateConfig(fp16=True)"]
        Engine["model.engine"]
    end
    
    subgraph "Runtime"
        TRTInf["TensorRT Inference<br/>~2x speedup"]
    end
    
    PTModels --> Frame
    Frame --> Export
    Export --> ONNX
    ONNX --> Optimize
    Optimize --> ONNXOpt
    ONNXOpt --> Build
    Build --> Engine
    Engine --> TRTInf
```

**Sources:** [torch2trt.py:1-131]()

---

## Connection Manager API

The `ConnectionManager` class handles WebSocket lifecycle and queue management for real-time streaming.

**Class Methods**

| Method | Signature | Description |
|--------|-----------|-------------|
| `connect` | `async (user_id, websocket, max_queue_size) -> None` | Establishes WebSocket connection and initializes queues |
| `disconnect` | `async (user_id, pipeline) -> None` | Closes connection and cleans up resources |
| `check_user` | `(user_id) -> bool` | Checks if user ID exists |
| `get_user_count` | `() -> int` | Returns number of active connections |
| `update_data` | `async (user_id, params) -> None` | Updates user parameters (e.g., restart signal) |
| `send_json` | `async (user_id, data) -> None` | Sends JSON message to user |
| `get_frame` | `async (user_id) -> bytes` | Retrieves next output frame from queue |
| `put_frames_to_output_queue` | `async (user_id, frames) -> None` | Adds generated frames to output queue |
| `get_output_queue_size` | `async (user_id) -> int` | Returns current output queue size |

[webcam/connection_manager.py]() (referenced in [inference_online.py:24, 44, 64-90]())

**Queue Architecture**

Each connected user has three multiprocessing queues:

1. **input_queue** - Receives input frames from client
2. **output_queue** - Buffers generated frames for client
3. **reference_queue** - Handles reference image updates

[inference_online.py:24-25]()

**Exception Handling**

```python
class ServerFullException(Exception):
    pass
```

Raised when `max_queue_size` limit is exceeded during connection.

[webcam/connection_manager.py]() (referenced in [inference_online.py:24, 75-76]())

---

## Configuration Data Structures

### Args (Config Container)

The `Args` class from `webcam.config` contains server configuration:

```python
@dataclass
class Args:
    host: str = "0.0.0.0"
    port: int = 7860
    reload: bool = False
    max_queue_size: int = 10
    ssl_certfile: Optional[str] = None
    ssl_keyfile: Optional[str] = None
```

[webcam/config.py]() (referenced in [inference_online.py:22, 40]())

### Pipeline Configuration

The main configuration YAML structure:

| Key | Type | Description |
|-----|------|-------------|
| `pretrained_base_model_path` | str | Path to Stable Diffusion base model |
| `vae_model_path` | str | Path to VAE model |
| `image_encoder_path` | str | Path to CLIP image encoder |
| `denoising_unet_path` | str | Path to denoising UNet weights |
| `reference_unet_path` | str | Path to reference UNet weights |
| `motion_encoder_path` | str | Path to motion encoder weights |
| `pose_guider_path` | str | Path to pose guider weights |
| `temporal_module_path` | str | Path to temporal module weights |
| `motion_extractor_path` | str | Path to motion extractor weights |
| `inference_config` | str | Path to inference stage config |
| `onnx_path` | str | Output path for ONNX export |
| `onnx_opt_path` | str | Output path for optimized ONNX |
| `tensorrt_target_model` | str | Output path for TensorRT engine |
| `weight_dtype` | str | "fp16" or "fp32" |

[torch2trt.py:31-35](), [inference_offline.py:45-56]()

### Inference Stage Configuration

The `inference_config` YAML specifies UNet architecture and scheduler:

```python
unet_additional_kwargs = OmegaConf.to_container(
    infer_config.unet_additional_kwargs
)
noise_scheduler_kwargs = OmegaConf.to_container(
    infer_config.noise_scheduler_kwargs
)
```

[torch2trt.py:37-40]()

**Key Parameters:**

- `unet_additional_kwargs.use_motion_module` - Enable temporal modules
- `unet_additional_kwargs.motion_module_kwargs` - Temporal attention config
- `noise_scheduler_kwargs.num_train_timesteps` - 1000 (standard DDPM)
- `noise_scheduler_kwargs.beta_schedule` - "linear" or "scaled_linear"

For detailed configuration parameters, see [Inference Stage Configuration](#5.4).

---

## Utility Functions Reference

### Image Format Conversion

**bytes_to_pil**
```python
def bytes_to_pil(image_bytes: bytes) -> PIL.Image.Image
```
Converts raw bytes to PIL Image object.

[webcam/util.py]() (referenced in [inference_online.py:23, 225]())

**bytes_to_tensor**
```python
def bytes_to_tensor(image_bytes: bytes) -> torch.Tensor
```
Converts raw bytes directly to PyTorch tensor for pipeline input.

[webcam/util.py]() (referenced in [inference_online.py:23, 116]())

**pil_to_frame**
```python
def pil_to_frame(image: PIL.Image.Image) -> bytes
```
Converts PIL Image to MJPEG frame bytes for WebSocket streaming.

[webcam/util.py]() (referenced in [inference_online.py:23, 189]())

### Face Cropping

**crop_face**
```python
def crop_face(
    image: PIL.Image.Image,
    face_mesh: mp.solutions.face_mesh.FaceMesh
) -> np.ndarray
```
Crops and aligns face region using MediaPipe face mesh detection.

[src/utils/util.py]() (referenced in [inference_offline.py:20, 189, 201]())

### Video I/O

**save_videos_grid**
```python
def save_videos_grid(
    videos: torch.Tensor,          # Shape: (B, C, F, H, W)
    path: str,
    n_rows: int = 1,
    fps: int = 25,
    crf: int = 23                  # Constant rate factor for quality
) -> None
```
Saves video tensor to MP4 file with optional grid layout.

[src/utils/util.py]() (referenced in [inference_offline.py:20, 241-246]())

### Keypoint Visualization

**draw_keypoints**
```python
def draw_keypoints(
    keypoints: torch.Tensor,       # Shape: (F, 21, 2), keypoint coordinates
    device: torch.device
) -> torch.Tensor                  # Shape: (F, C, H, W), heatmap images
```
Renders 21-point facial keypoints as multi-channel heatmap images for pose conditioning.

[src/utils/util.py]() (referenced in [src/pipelines/pipeline_pose2vid.py:31, 549, 581]())

---

## Multiprocessing Architecture

The online inference system uses multiprocessing to isolate compute-intensive inference from I/O operations.

**Process Structure:**

```python
# Main process runs FastAPI server
mp.set_start_method("spawn", force=True)
pipeline = Pipeline(config, device)  # Spawns worker process internally
```

[inference_online.py:291-294]()

**Worker Process:**

The `Pipeline` class (from `webcam.vid2vid_trt.py` or `webcam.vid2vid.py`) spawns a daemon worker process:

```python
self.worker_process = mp.Process(
    target=self._worker_loop,
    args=(input_queue, output_queue, reference_queue),
    daemon=True
)
self.worker_process.start()
```

**Queue Communication:**

| Queue | Direction | Data Type | Purpose |
|-------|-----------|-----------|---------|
| `input_queue` | Main → Worker | `torch.Tensor` | Input frames from webcam |
| `output_queue` | Worker → Main | `PIL.Image` | Generated frames |
| `reference_queue` | Main → Worker | `PIL.Image` | Reference image updates |

**Lifecycle Methods:**

```python
pipeline.accept_new_params(params)    # Add to input queue
images = pipeline.produce_outputs()    # Get from output queue (non-blocking)
pipeline.fuse_reference(ref_image)    # Update reference via reference queue
```

[inference_online.py:119, 184, 226]()

```mermaid
graph TB
    subgraph "Main Process [inference_online.py]"
        FastAPI["FastAPI Server<br/>Uvicorn ASGI"]
        WSHandler["WebSocket Handler<br/>handle_websocket_input()"]
        Sender["Frame Sender<br/>push_results_to_client()"]
        PredThread["Prediction Thread<br/>prediction_loop()"]
    end
    
    subgraph "Multiprocessing Queues"
        InQ["input_queue<br/>mp.Queue"]
        OutQ["output_queue<br/>mp.Queue"]
        RefQ["reference_queue<br/>mp.Queue"]
    end
    
    subgraph "Worker Process [vid2vid_trt.py]"
        WorkerLoop["_worker_loop()"]
        Inference["PersonaLive Inference<br/>TensorRT/PyTorch"]
    end
    
    WSHandler -->|"bytes_to_tensor()"| InQ
    InQ --> WorkerLoop
    WorkerLoop --> Inference
    Inference --> OutQ
    OutQ -->|"pil_to_frame()"| Sender
    Sender -->|"WebSocket"| WSHandler
    
    FastAPI --> WSHandler
    Sender --> PredThread
    
    WSHandler -->|"upload_reference_image"| RefQ
    RefQ --> WorkerLoop
```

**Sources:** [inference_online.py:25-32, 119, 184-197, 221-230, 287-294]()

---

## Scheduler API

### DDIMScheduler

The DDIM scheduler implements deterministic sampling for the diffusion process.

**Initialization:**
```python
scheduler = DDIMScheduler(**noise_scheduler_kwargs)
scheduler.to(device)
scheduler.set_step_length(333)  # Sets stride between timesteps
```

[torch2trt.py:75-78]()

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `set_step_length` | `(step_length: int) -> None` | Configures timestep stride (333 for 4-step inference) |
| `add_noise` | `(original_samples, noise, timesteps) -> torch.Tensor` | Adds noise at specified timesteps |
| `step` | `(model_output, timestep, sample, **kwargs) -> Tuple[torch.Tensor, torch.Tensor]` | Single denoising step, returns (denoised_sample, pred_original) |

[src/scheduler/scheduler_ddim.py]() (referenced in [src/pipelines/pipeline_pose2vid.py:75-76, 530, 657-661]())

**Timestep Configuration:**

For 4-step inference with temporal_adaptive_step=4:
```python
timesteps = torch.tensor([0, 0, 0, 0, 333, 333, 333, 333, 
                          666, 666, 666, 666, 999, 999, 999, 999], device=device)
```

Each temporal window of 4 frames uses 4 timesteps, reversed per denoising iteration.

[torch2trt.py:77]()
[src/pipelines/pipeline_pose2vid.py:472-473, 632]()

**Sources:** [torch2trt.py:75-78](), [src/pipelines/pipeline_pose2vid.py:8, 75-76, 472-473, 530, 657-661]()