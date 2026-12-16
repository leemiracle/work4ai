<!-- source: DeepWiki mcp.deepwiki.com · repo guoyww/AnimateDiff · page 8 API Reference · fetched 2026-11-19 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [animatediff/models/attention.py](animatediff/models/attention.py)
- [animatediff/models/motion_module.py](animatediff/models/motion_module.py)
- [animatediff/models/resnet.py](animatediff/models/resnet.py)
- [animatediff/models/sparse_controlnet.py](animatediff/models/sparse_controlnet.py)
- [animatediff/models/unet.py](animatediff/models/unet.py)
- [animatediff/models/unet_blocks.py](animatediff/models/unet_blocks.py)
- [animatediff/pipelines/pipeline_animation.py](animatediff/pipelines/pipeline_animation.py)
- [animatediff/utils/convert_from_ckpt.py](animatediff/utils/convert_from_ckpt.py)

</details>



This API Reference provides detailed documentation for the AnimateDiff library's programming interfaces, focusing on core classes, methods, and parameters. This guide is intended for developers who want to programmatically integrate animation capabilities into their applications or extend the functionality of AnimateDiff.

For general usage instructions via the command line interface or web UI, see [Using AnimateDiff](#4).

## API Architecture Overview

AnimateDiff exposes several key components that work together to generate animations from text prompts. The main entry point is the `AnimationPipeline` class, which orchestrates the generation process by coordinating multiple specialized models.

```mermaid
classDiagram
    class AnimationPipeline {
        +__init__(vae, text_encoder, tokenizer, unet, scheduler, controlnet)
        +__call__(prompt, video_length, height, width, ...)
        +enable_vae_slicing()
        +disable_vae_slicing()
        +decode_latents(latents)
        +prepare_latents(batch_size, num_channels, video_length, ...)
    }
    
    class UNet3DConditionModel {
        +__init__(sample_size, in_channels, out_channels, ...)
        +forward(sample, timestep, encoder_hidden_states, ...)
        +from_pretrained_2d(pretrained_model_path, ...)
    }
    
    class SparseControlNetModel {
        +__init__(in_channels, conditioning_channels, ...)
        +forward(sample, timestep, encoder_hidden_states, controlnet_cond, ...)
        +from_unet(unet, ...)
    }
    
    class VanillaTemporalModule {
        +__init__(in_channels, num_attention_heads, ...)
        +forward(input_tensor, temb, encoder_hidden_states, ...)
    }
    
    AnimationPipeline --> UNet3DConditionModel: uses
    AnimationPipeline --> SparseControlNetModel: optionally uses
    UNet3DConditionModel --> VanillaTemporalModule: contains motion modules
```

Sources: [animatediff/pipelines/pipeline_animation.py](), [animatediff/models/unet.py](), [animatediff/models/motion_module.py](), [animatediff/models/sparse_controlnet.py]()

## Core Components

### AnimationPipeline

The `AnimationPipeline` is the primary interface for generating animations. It handles the end-to-end process from text prompt to video output.

#### Constructor

```python
def __init__(
    self,
    vae: AutoencoderKL,
    text_encoder: CLIPTextModel,
    tokenizer: CLIPTokenizer,
    unet: UNet3DConditionModel,
    scheduler: Union[DDIMScheduler, PNDMScheduler, LMSDiscreteScheduler, 
                    EulerDiscreteScheduler, EulerAncestralDiscreteScheduler, 
                    DPMSolverMultistepScheduler],
    controlnet: Union[SparseControlNetModel, None] = None,
)
```

**Parameters:**
- `vae`: Variational autoencoder for decoding latents to pixels
- `text_encoder`: Text encoder model (CLIP)
- `tokenizer`: Tokenizer for the text encoder
- `unet`: 3D UNet model with motion modules
- `scheduler`: Diffusion scheduler for the denoising process
- `controlnet`: Optional SparseControlNet for spatial control

#### Generation Method

```python
def __call__(
    self,
    prompt: Union[str, List[str]],
    video_length: Optional[int],
    height: Optional[int] = None,
    width: Optional[int] = None,
    num_inference_steps: int = 50,
    guidance_scale: float = 7.5,
    negative_prompt: Optional[Union[str, List[str]]] = None,
    num_videos_per_prompt: Optional[int] = 1,
    eta: float = 0.0,
    generator: Optional[Union[torch.Generator, List[torch.Generator]]] = None,
    latents: Optional[torch.FloatTensor] = None,
    output_type: Optional[str] = "tensor",
    return_dict: bool = True,
    callback: Optional[Callable[[int, int, torch.FloatTensor], None]] = None,
    callback_steps: Optional[int] = 1,
    controlnet_images: torch.FloatTensor = None,
    controlnet_image_index: list = [0],
    controlnet_conditioning_scale: Union[float, List[float]] = 1.0,
    **kwargs,
) -> Union[AnimationPipelineOutput, Tuple]
```

**Parameters:**
- `prompt`: Text description of the desired animation
- `video_length`: Number of frames to generate
- `height`/`width`: Dimensions of the output video (defaults to UNet's sample size)
- `num_inference_steps`: Number of denoising steps
- `guidance_scale`: Controls the influence of the text prompt (>1 enables classifier-free guidance)
- `negative_prompt`: What to avoid in the generated animation
- `num_videos_per_prompt`: Number of videos to generate per prompt
- `eta`: Controls the stochasticity (only used with DDIM scheduler)
- `generator`: Random number generator for reproducibility
- `latents`: Optional pre-generated latents
- `output_type`: "tensor" or other format
- `controlnet_images`: Control images for SparseControlNet
- `controlnet_image_index`: Which frames to apply control to
- `controlnet_conditioning_scale`: Strength of control signal

**Returns:**
- `AnimationPipelineOutput` containing the generated video as a tensor

#### Utility Methods

```python
def enable_vae_slicing(self)
def disable_vae_slicing(self)
def enable_sequential_cpu_offload(self, gpu_id=0)
def decode_latents(self, latents)
def prepare_latents(self, batch_size, num_channels_latents, video_length, height, width, dtype, device, generator, latents=None)
```

Sources: [animatediff/pipelines/pipeline_animation.py:42-465]()

### UNet3DConditionModel

The `UNet3DConditionModel` is the core diffusion model that's adapted to work with temporal data. It incorporates motion modules to ensure temporal consistency in animations.

#### Constructor

```python
def __init__(
    self,
    sample_size: Optional[int] = None,
    in_channels: int = 4,
    out_channels: int = 4,
    center_input_sample: bool = False,
    flip_sin_to_cos: bool = True,
    freq_shift: int = 0,      
    down_block_types: Tuple[str] = (
        "CrossAttnDownBlock3D",
        "CrossAttnDownBlock3D",
        "CrossAttnDownBlock3D",
        "DownBlock3D",
    ),
    mid_block_type: str = "UNetMidBlock3DCrossAttn",
    up_block_types: Tuple[str] = (
        "UpBlock3D",
        "CrossAttnUpBlock3D",
        "CrossAttnUpBlock3D",
        "CrossAttnUpBlock3D"
    ),
    # Many more parameters...
    use_motion_module: bool = False,
    motion_module_resolutions: Tuple[int] = (1, 2, 4, 8),
    motion_module_mid_block: bool = False,
    motion_module_decoder_only: bool = False,
    motion_module_type: Optional[str] = None,
    motion_module_kwargs: dict = {},
    # More parameters...
)
```

**Notable Parameters:**
- `sample_size`: Base resolution for the model
- `in_channels`/`out_channels`: Channel dimensions for input/output
- `down_block_types`/`up_block_types`: Architecture configuration
- `use_motion_module`: Whether to use motion modules
- `motion_module_resolutions`: At what resolutions to apply motion modules
- `motion_module_type`: Type of motion module to use ("Vanilla" is default)
- `motion_module_kwargs`: Configuration for motion modules

#### Forward Method

```python
def forward(
    self,
    sample: torch.FloatTensor,
    timestep: Union[torch.Tensor, float, int],
    encoder_hidden_states: torch.Tensor,
    class_labels: Optional[torch.Tensor] = None,
    attention_mask: Optional[torch.Tensor] = None,
    down_block_additional_residuals: Optional[Tuple[torch.Tensor]] = None,
    mid_block_additional_residual: Optional[torch.Tensor] = None,
    return_dict: bool = True,
) -> Union[UNet3DConditionOutput, Tuple]
```

**Parameters:**
- `sample`: Input tensor (batch, channels, frames, height, width)
- `timestep`: Current denoising timestep
- `encoder_hidden_states`: Text embeddings
- `down_block_additional_residuals`/`mid_block_additional_residual`: Used for ControlNet integration
- `return_dict`: Whether to return output as a dataclass

**Returns:**
- `UNet3DConditionOutput` containing the denoised sample

#### Loading Pretrained Models

```python
@classmethod
def from_pretrained_2d(cls, pretrained_model_name_or_path, unet_additional_kwargs={}, **kwargs)
```

**Parameters:**
- `pretrained_model_name_or_path`: Path to a pretrained 2D UNet
- `unet_additional_kwargs`: Additional arguments for the 3D UNet
- `**kwargs`: Additional loading options

**Returns:**
- Configured `UNet3DConditionModel` with loaded weights

Sources: [animatediff/models/unet.py:38-571]()

### Motion Modules

Motion modules provide temporal consistency in generated animations. The primary implementation is `VanillaTemporalModule`.

#### Getting a Motion Module

```python
def get_motion_module(
    in_channels,
    motion_module_type: str, 
    motion_module_kwargs: dict
)
```

**Parameters:**
- `in_channels`: Number of input channels
- `motion_module_type`: Type of motion module (currently supports "Vanilla")
- `motion_module_kwargs`: Configuration for the module

**Returns:**
- A motion module instance

#### VanillaTemporalModule

```python
class VanillaTemporalModule(nn.Module):
    def __init__(
        self,
        in_channels,
        num_attention_heads = 8,
        num_transformer_block = 2,
        attention_block_types = ("Temporal_Self", "Temporal_Self"),
        cross_frame_attention_mode = None,
        temporal_position_encoding = False,
        temporal_position_encoding_max_len = 24,
        temporal_attention_dim_div = 1,
        zero_initialize = True,
    )
```

**Parameters:**
- `in_channels`: Number of input channels
- `num_attention_heads`: Number of attention heads in temporal transformer
- `num_transformer_block`: Number of transformer blocks
- `attention_block_types`: Types of attention to use
- `temporal_position_encoding`: Whether to use positional encoding
- `temporal_position_encoding_max_len`: Maximum length for positional encoding
- `zero_initialize`: Whether to initialize the output projection to zero

#### Forward Method

```python
def forward(self, input_tensor, temb, encoder_hidden_states, attention_mask=None, anchor_frame_idx=None)
```

**Parameters:**
- `input_tensor`: Input feature map
- `temb`: Time embedding
- `encoder_hidden_states`: Text embeddings
- `attention_mask`: Optional attention mask
- `anchor_frame_idx`: Optional anchor frame index

**Returns:**
- Processed tensor with temporal consistency

Sources: [animatediff/models/motion_module.py:39-331]()

### SparseControlNetModel

The `SparseControlNetModel` allows for spatial control over generated animations using guide images.

#### Constructor

```python
def __init__(
    self,
    in_channels: int = 4,
    conditioning_channels: int = 3,
    flip_sin_to_cos: bool = True,
    freq_shift: int = 0,
    down_block_types: Tuple[str] = (
        "CrossAttnDownBlock2D",
        "CrossAttnDownBlock2D",
        "CrossAttnDownBlock2D",
        "DownBlock2D",
    ),
    # Many more parameters...
    use_motion_module = True,
    motion_module_resolutions = (1, 2, 4, 8),
    motion_module_mid_block = False,
    motion_module_type = "Vanilla",
    motion_module_kwargs = {
        # Default motion module configuration
    },
    concate_conditioning_mask: bool = True,
    use_simplified_condition_embedding: bool = False,
    set_noisy_sample_input_to_zero: bool = False,
)
```

**Notable Parameters:**
- `conditioning_channels`: Number of channels in control images
- `use_motion_module`: Whether to use motion modules
- `concate_conditioning_mask`: Whether to concatenate mask with conditioning
- `use_simplified_condition_embedding`: Use simpler conditioning embedding

#### Forward Method

```python
def forward(
    self,
    sample: torch.FloatTensor,
    timestep: Union[torch.Tensor, float, int],
    encoder_hidden_states: torch.Tensor,
    controlnet_cond: torch.FloatTensor,
    conditioning_mask: Optional[torch.FloatTensor] = None,
    conditioning_scale: float = 1.0,
    class_labels: Optional[torch.Tensor] = None,
    attention_mask: Optional[torch.Tensor] = None,
    cross_attention_kwargs: Optional[Dict[str, Any]] = None,
    guess_mode: bool = False,
    return_dict: bool = True,
) -> Union[SparseControlNetOutput, Tuple]
```

**Parameters:**
- `sample`: Input latent tensor
- `timestep`: Current denoising timestep
- `encoder_hidden_states`: Text embeddings
- `controlnet_cond`: Control images
- `conditioning_mask`: Where to apply control
- `conditioning_scale`: Strength of control
- `guess_mode`: Enable "guess mode" for stronger guidance

**Returns:**
- `SparseControlNetOutput` containing residual connections for the UNet

#### Creating from UNet

```python
@classmethod
def from_unet(
    cls,
    unet: UNet2DConditionModel,
    controlnet_conditioning_channel_order: str = "rgb",
    conditioning_embedding_out_channels: Optional[Tuple[int]] = (16, 32, 96, 256),
    load_weights_from_unet: bool = True,
    controlnet_additional_kwargs: dict = {},
)
```

**Parameters:**
- `unet`: UNet model to base the ControlNet on
- `load_weights_from_unet`: Whether to load weights from the UNet
- `controlnet_additional_kwargs`: Additional configuration

**Returns:**
- Configured `SparseControlNetModel`

Sources: [animatediff/models/sparse_controlnet.py:85-582]()

## Data Flow

The following diagram illustrates the data flow during the animation generation process:

```mermaid
flowchart TD
    subgraph "Input Components"
        Prompt["Text Prompt"]
        CtrlImg["Control Images (optional)"]
        SeedGen["Random Seed / Generator"]
    end
    
    subgraph "AnimationPipeline"
        TextProc["Text Processing\n_encode_prompt()"]
        InitLat["Initial Latents\nprepare_latents()"]
        
        subgraph "Denoising Loop"
            ScaleIn["Scale Input\nscale_model_input()"]
            CtrlNet["SparseControlNet\n(if enabled)"]
            UNetProc["UNet3DCondition\nforward()"]
            CFG["Classifier-Free Guidance\nApply guidance_scale"]
            SchedStep["Scheduler Step\nstep()"]
        end
        
        DecLatent["Decode Latents\ndecode_latents()"]
    end
    
    Output["Animation Output"]
    
    Prompt --> TextProc
    SeedGen --> InitLat
    CtrlImg --> CtrlNet
    
    TextProc --> Denoising Loop
    InitLat --> Denoising Loop
    
    ScaleIn --> CtrlNet --> UNetProc
    ScaleIn --> UNetProc
    UNetProc --> CFG --> SchedStep
    
    SchedStep --> |next iteration| ScaleIn
    SchedStep --> |final step| DecLatent
    
    DecLatent --> Output
```

Sources: [animatediff/pipelines/pipeline_animation.py:318-465]()

## UNet3D Architecture

The following diagram shows the architecture of the UNet3D model with motion modules:

```mermaid
flowchart TD
    Input["Input Latent\n[b, c, f, h, w]"]
    
    subgraph "Down Blocks"
        DownBlock1["Down Block 1\nCrossAttnDownBlock3D"]
        DownBlock2["Down Block 2\nCrossAttnDownBlock3D"]
        DownBlock3["Down Block 3\nCrossAttnDownBlock3D"]
        DownBlock4["Down Block 4\nDownBlock3D"]
        
        MM1["Motion Module\nResolution 1"]
        MM2["Motion Module\nResolution 2"]
        MM3["Motion Module\nResolution 4"]
        MM4["Motion Module\nResolution 8"]
    end
    
    subgraph "Mid Block"
        MidBlock["UNetMidBlock3DCrossAttn"]
        MidMM["Motion Module\n(if mid_block=True)"]
    end
    
    subgraph "Up Blocks"
        UpBlock1["Up Block 1\nUpBlock3D"]
        UpBlock2["Up Block 2\nCrossAttnUpBlock3D"]
        UpBlock3["Up Block 3\nCrossAttnUpBlock3D"]
        UpBlock4["Up Block 4\nCrossAttnUpBlock3D"]
        
        MMUP1["Motion Module\nResolution 8"]
        MMUP2["Motion Module\nResolution 4"]
        MMUP3["Motion Module\nResolution 2"]
        MMUP4["Motion Module\nResolution 1"]
    end
    
    Output["Output Latent\n[b, c, f, h, w]"]
    
    Input --> DownBlock1
    DownBlock1 --> MM1 --> DownBlock2
    DownBlock2 --> MM2 --> DownBlock3
    DownBlock3 --> MM3 --> DownBlock4
    DownBlock4 --> MM4 --> MidBlock
    
    MidBlock --> MidMM --> UpBlock1
    UpBlock1 --> MMUP1 --> UpBlock2
    UpBlock2 --> MMUP2 --> UpBlock3
    UpBlock3 --> MMUP3 --> UpBlock4
    UpBlock4 --> MMUP4 --> Output
    
    %% Skip connections are implied
```

Sources: [animatediff/models/unet.py:41-249](), [animatediff/models/unet_blocks.py:12-765]()

## Motion Module Architecture

The temporal transformer architecture inside motion modules:

```mermaid
flowchart TD
    Input["Input Feature Map\n[b, c, f, h, w]"]
    
    Reshape["Reshape to\n[b×f, c, h, w]"]
    Norm["GroupNorm"]
    Project["Project to Inner Dimension"]
    
    subgraph "Temporal Transformer Blocks"
        TempAttn["Temporal Self-Attention\nVersatileAttention"]
        FF["Feed Forward"]
    end
    
    Restore["Reshape back to\n[b, c, f, h, w]"]
    
    Input --> Reshape --> Norm --> Project
    Project --> TempAttn --> FF --> Restore --> Output
    
    Output["Output Feature Map\n[b, c, f, h, w]"]
```

Sources: [animatediff/models/motion_module.py:87-160]()

## Usage Examples

### Basic Animation Generation

```python
from animatediff.pipelines.pipeline_animation import AnimationPipeline
from diffusers import AutoencoderKL, DDIMScheduler, UNet2DConditionModel
from transformers import CLIPTextModel, CLIPTokenizer
from animatediff.models.unet import UNet3DConditionModel

# Load components
vae = AutoencoderKL.from_pretrained("stabilityai/sd-vae-ft-mse")
text_encoder = CLIPTextModel.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="text_encoder")
tokenizer = CLIPTokenizer.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="tokenizer")
unet = UNet3DConditionModel.from_pretrained_2d(
    "runwayml/stable-diffusion-v1-5", 
    subfolder="unet",
    unet_additional_kwargs={
        "use_motion_module": True,
        "motion_module_type": "Vanilla",
        "motion_module_kwargs": {
            "num_attention_heads": 8,
            "attention_head_dim": 64,
            "num_transformer_block": 2,
        }
    }
)
scheduler = DDIMScheduler.from_pretrained("runwayml/stable-diffusion-v1-5", subfolder="scheduler")

# Create pipeline
pipeline = AnimationPipeline(
    vae=vae,
    text_encoder=text_encoder,
    tokenizer=tokenizer,
    unet=unet,
    scheduler=scheduler
)

# Generate animation
output = pipeline(
    prompt="A beautiful sunset over the ocean",
    video_length=16,  # 16 frames
    height=512,
    width=512,
    num_inference_steps=50,
    guidance_scale=7.5
)

# Process output
video = output.videos[0]  # [channels, frames, height, width]
```

### Using SparseControlNet

```python
from animatediff.models.sparse_controlnet import SparseControlNetModel
import torch

# Load ControlNet
controlnet = SparseControlNetModel.from_unet(
    unet,
    controlnet_conditioning_channel_order="rgb",
    use_motion_module=True
)

# Create pipeline with ControlNet
pipeline = AnimationPipeline(
    vae=vae,
    text_encoder=text_encoder,
    tokenizer=tokenizer,
    unet=unet,
    scheduler=scheduler,
    controlnet=controlnet
)

# Prepare control images (first and last frames)
control_images = torch.randn(1, 3, 2, 512, 512)  # [batch, channels, frames, height, width]

# Generate with control
output = pipeline(
    prompt="A beautiful sunset over the ocean",
    video_length=16,
    height=512,
    width=512,
    num_inference_steps=50,
    guidance_scale=7.5,
    controlnet_images=control_images,
    controlnet_image_index=[0, 15],  # Control first and last frames
    controlnet_conditioning_scale=1.0
)
```

## Configuration Options

### Motion Module Configurations

| Parameter | Type | Description |
|-----------|------|-------------|
| `motion_module_type` | str | Type of motion module ("Vanilla") |
| `num_attention_heads` | int | Number of attention heads in temporal transformer |
| `num_transformer_block` | int | Number of transformer blocks |
| `attention_block_types` | Tuple[str] | Types of attention blocks (e.g., "Temporal_Self") |
| `temporal_position_encoding` | bool | Whether to use positional encoding |
| `temporal_position_encoding_max_len` | int | Maximum sequence length for positional encoding |
| `temporal_attention_dim_div` | int | Divider for attention dimension |

### Diffusion Schedulers

AnimateDiff supports the following schedulers from Diffusers:

| Scheduler | Description |
|-----------|-------------|
| `DDIMScheduler` | Denoising Diffusion Implicit Models scheduler |
| `PNDMScheduler` | Pseudo Numerical Methods for Diffusion Models scheduler |
| `LMSDiscreteScheduler` | Linear Multistep scheduler |
| `EulerDiscreteScheduler` | Euler scheduler |
| `EulerAncestralDiscreteScheduler` | Euler ancestral scheduler |
| `DPMSolverMultistepScheduler` | DPM-Solver++ scheduler |

## Error Handling

Common exceptions that may be raised:

1. `ValueError`: 
   - When input dimensions are invalid (e.g., height/width not divisible by 8)
   - When incompatible parameters are provided

2. `RuntimeError`:
   - When CUDA runs out of memory
   - When tensor shapes are incompatible

3. `ImportError`:
   - When optional dependencies like xformers are missing but required