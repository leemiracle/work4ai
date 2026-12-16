<!-- source: DeepWiki mcp.deepwiki.com · repo GVCLab/PersonaLive · page 7 Configuration · fetched 2026-11-12 -->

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

