<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 10 API Reference · fetched 2026-11-12 -->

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