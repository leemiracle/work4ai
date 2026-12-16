<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 5 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



This document covers the various user interfaces available in the Wan2.1 video generation system. It describes the command line interface, web-based Gradio interfaces, and external integrations that allow users to interact with the Wan2.1 models for text-to-video, image-to-video, and other generation tasks.

For information about the underlying model architectures and generation algorithms, see [Core Generation Models](#6). For details about the command line interface specifically, see [Command Line Interface](#3). For prompt enhancement features, see [Prompt Extension](#4).

## Interface Architecture Overview

The Wan2.1 system provides multiple user interfaces that all access the same underlying model components but offer different interaction paradigms for various use cases.

### User Interface Ecosystem

```mermaid
graph TD
    subgraph "User Interface Layer"
        CLI["generate.py CLI"]
        GRADIO_T2V["gradio/t2v_*_singleGPU.py"]
        GRADIO_I2V["gradio/i2v_14B_singleGPU.py"]
        GRADIO_FLF2V["gradio/flf2v_14B_singleGPU.py"]
        GRADIO_VACE["gradio/vace.py"]
        GRADIO_T2I["gradio/t2i_14B_singleGPU.py"]
        DIFFUSERS["WanPipeline / WanImageToVideoPipeline"]
        COMFYUI["ComfyUI Nodes"]
    end
    
    subgraph "Core Model Classes"
        WAN_T2V["wan.WanT2V"]
        WAN_I2V["wan.WanI2V"]
        WAN_FLF2V["wan.WanFLF2V"]
        WAN_VACE["wan.WanVace"]
    end
    
    subgraph "Configuration System"
        WAN_CONFIGS["WAN_CONFIGS"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS"]
    end
    
    subgraph "Prompt Enhancement"
        DASH_EXPANDER["DashScopePromptExpander"]
        QWEN_EXPANDER["QwenPromptExpander"]
    end
    
    CLI --> WAN_T2V
    CLI --> WAN_I2V
    CLI --> WAN_FLF2V
    CLI --> WAN_VACE
    
    GRADIO_T2V --> WAN_T2V
    GRADIO_I2V --> WAN_I2V
    GRADIO_FLF2V --> WAN_FLF2V
    GRADIO_VACE --> WAN_VACE
    GRADIO_T2I --> WAN_T2V
    
    DIFFUSERS --> WAN_T2V
    DIFFUSERS --> WAN_I2V
    
    WAN_T2V --> WAN_CONFIGS
    WAN_I2V --> WAN_CONFIGS
    WAN_FLF2V --> WAN_CONFIGS
    WAN_VACE --> WAN_CONFIGS
    
    GRADIO_I2V --> MAX_AREA_CONFIGS
    GRADIO_T2V --> MAX_AREA_CONFIGS
    
    CLI --> DASH_EXPANDER
    CLI --> QWEN_EXPANDER
    GRADIO_T2V --> DASH_EXPANDER
    GRADIO_I2V --> DASH_EXPANDER
    GRADIO_T2I --> QWEN_EXPANDER
```

Sources: [README.md:1-668](), [gradio/i2v_14B_singleGPU.py:1-289](), [gradio/t2i_14B_singleGPU.py:1-207]()

### Interface Data Flow

```mermaid
graph LR
    subgraph "Input Processing"
        USER_INPUT["User Input"]
        PROMPT_ENHANCE["Prompt Enhancement"]
        MEDIA_UPLOAD["Media Upload"]
    end
    
    subgraph "Interface Layer"
        GRADIO_INTERFACE["Gradio Interface Functions"]
        CLI_PARSER["CLI Argument Parser"]
        DIFFUSERS_PIPELINE["Diffusers Pipeline"]
    end
    
    subgraph "Model Execution"
        WAN_MODEL_INSTANCE["wan.WanT2V/WanI2V/WanFLF2V/WanVace"]
        GENERATE_METHOD["model.generate()"]
        CACHE_UTILS["cache_video() / cache_image()"]
    end
    
    subgraph "Output Processing"
        OUTPUT_FILE["Generated Video/Image Files"]
        GRADIO_DISPLAY["Gradio Display Components"]
    end
    
    USER_INPUT --> PROMPT_ENHANCE
    USER_INPUT --> MEDIA_UPLOAD
    PROMPT_ENHANCE --> GRADIO_INTERFACE
    MEDIA_UPLOAD --> GRADIO_INTERFACE
    USER_INPUT --> CLI_PARSER
    USER_INPUT --> DIFFUSERS_PIPELINE
    
    GRADIO_INTERFACE --> WAN_MODEL_INSTANCE
    CLI_PARSER --> WAN_MODEL_INSTANCE
    DIFFUSERS_PIPELINE --> WAN_MODEL_INSTANCE
    
    WAN_MODEL_INSTANCE --> GENERATE_METHOD
    GENERATE_METHOD --> CACHE_UTILS
    CACHE_UTILS --> OUTPUT_FILE
    OUTPUT_FILE --> GRADIO_DISPLAY
```

Sources: [gradio/i2v_14B_singleGPU.py:101-146](), [gradio/t2i_14B_singleGPU.py:35-61]()

## Command Line Interface

The primary command line interface is provided through `generate.py`, which supports all generation tasks with comprehensive parameter control.

### CLI Task Configuration

| Task | Model Class | Supported Resolutions | Configuration Key |
|------|-------------|----------------------|------------------|
| `t2v-14B` | `wan.WanT2V` | 480P, 720P | `WAN_CONFIGS['t2v-14B']` |
| `t2v-1.3B` | `wan.WanT2V` | 480P | `WAN_CONFIGS['t2v-1.3B']` |
| `i2v-14B` | `wan.WanI2V` | 480P, 720P | `WAN_CONFIGS['i2v-14B']` |
| `flf2v-14B` | `wan.WanFLF2V` | 720P | `WAN_CONFIGS['flf2v-14B']` |
| `vace-14B` | `wan.WanVace` | 480P, 720P | `WAN_CONFIGS['vace-14B']` |
| `vace-1.3B` | `wan.WanVace` | 480P | `WAN_CONFIGS['vace-1.3B']` |
| `t2i-14B` | `wan.WanT2V` | Various | `WAN_CONFIGS['t2i-14B']` |

### CLI Usage Examples

Basic text-to-video generation:
```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --prompt "Two anthropomorphic cats in comfy boxing gear"
```

Multi-GPU inference with distributed computing:
```bash
torchrun --nproc_per_node=8 generate.py --task t2v-14B --size 1280*720 --ckpt_dir ./Wan2.1-T2V-14B --dit_fsdp --t5_fsdp --ulysses_size 8
```

Sources: [README.md:124-196](), [README.md:304-318]()

## Gradio Web Interfaces

The Gradio interfaces provide user-friendly web applications for interactive video generation. Each interface is specialized for specific generation tasks.

### Gradio Interface Components

```mermaid
graph TD
    subgraph "Gradio Interface Structure"
        GRADIO_APP["gr.Blocks() Application"]
        INPUT_COMPONENTS["Input Components"]
        ADVANCED_OPTIONS["Advanced Options Accordion"]
        GENERATE_BUTTON["Generate Button"]
        OUTPUT_DISPLAY["Output Display"]
    end
    
    subgraph "Input Processing Functions"
        LOAD_MODEL["load_model()"]
        PROMPT_ENC["prompt_enc()"]
        GENERATION_FUNC["*_generation()"]
    end
    
    subgraph "Model Management"
        GLOBAL_MODEL_VAR["Global Model Variables"]
        MODEL_LOADING["Model Loading/Switching"]
        MEMORY_MANAGEMENT["gc.collect()"]
    end
    
    INPUT_COMPONENTS --> LOAD_MODEL
    INPUT_COMPONENTS --> PROMPT_ENC
    GENERATE_BUTTON --> GENERATION_FUNC
    
    LOAD_MODEL --> GLOBAL_MODEL_VAR
    LOAD_MODEL --> MODEL_LOADING
    LOAD_MODEL --> MEMORY_MANAGEMENT
    
    PROMPT_ENC --> GENERATION_FUNC
    GENERATION_FUNC --> OUTPUT_DISPLAY
```

Sources: [gradio/i2v_14B_singleGPU.py:28-84](), [gradio/i2v_14B_singleGPU.py:149-238]()

### Available Gradio Interfaces

| Interface File | Purpose | Model Support | Key Features |
|---------------|---------|---------------|--------------|
| `gradio/t2v_*_singleGPU.py` | Text-to-Video | T2V-14B, T2V-1.3B | Resolution selection, prompt enhancement |
| `gradio/i2v_14B_singleGPU.py` | Image-to-Video | I2V-14B | Multi-resolution support, image upload |
| `gradio/flf2v_14B_singleGPU.py` | First-Last-Frame-to-Video | FLF2V-14B | Dual frame upload, interpolation |
| `gradio/vace.py` | Video Creation and Editing | VACE-14B, VACE-1.3B | Multi-GPU support, video editing |
| `gradio/t2i_14B_singleGPU.py` | Text-to-Image | T2I-14B | Image generation, resolution control |

### Gradio Interface Features

Common features across all Gradio interfaces:

- **Prompt Enhancement**: Integration with `DashScopePromptExpander` and `QwenPromptExpander`
- **Advanced Options**: Configurable sampling steps, guide scale, shift scale, and seed
- **Model Management**: Dynamic model loading with memory management
- **Output Caching**: Automatic video/image caching using `cache_video()` and `cache_image()`

Example prompt enhancement implementation:
```python
def prompt_enc(prompt, img, tar_lang):
    global prompt_expander
    prompt_output = prompt_expander(prompt, image=img, tar_lang=tar_lang.lower())
    return prompt_output.prompt if prompt_output.status else prompt
```

Sources: [gradio/i2v_14B_singleGPU.py:87-99](), [gradio/t2i_14B_singleGPU.py:26-33]()

## Diffusers Integration

Wan2.1 models are integrated with the Hugging Face Diffusers library through specialized pipeline classes.

### Diffusers Pipeline Classes

| Pipeline Class | Purpose | Model Support | Key Parameters |
|---------------|---------|---------------|----------------|
| `WanPipeline` | Text-to-Video | T2V-14B, T2V-1.3B | `flow_shift`, `UniPCMultistepScheduler` |
| `WanImageToVideoPipeline` | Image-to-Video | I2V-14B | `CLIPVisionModel`, `AutoencoderKLWan` |

### Diffusers Usage Pattern

Text-to-Video with Diffusers:
```python
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.schedulers.scheduling_unipc_multistep import UniPCMultistepScheduler

model_id = "Wan-AI/Wan2.1-T2V-14B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae")
scheduler = UniPCMultistepScheduler(prediction_type='flow_prediction', use_flow_sigmas=True)
pipe = WanPipeline.from_pretrained(model_id, vae=vae, scheduler=scheduler)
```

Image-to-Video with Diffusers:
```python
from diffusers import AutoencoderKLWan, WanImageToVideoPipeline
from transformers import CLIPVisionModel

model_id = "Wan-AI/Wan2.1-I2V-14B-720P-Diffusers"
image_encoder = CLIPVisionModel.from_pretrained(model_id, subfolder="image_encoder")
vae = AutoencoderKLWan.from_pretrained(model_id, subfolder="vae")
pipe = WanImageToVideoPipeline.from_pretrained(model_id, vae=vae, image_encoder=image_encoder)
```

Sources: [README.md:225-253](), [README.md:337-377]()

## ComfyUI Integration

Wan2.1 models are integrated with ComfyUI through custom nodes, enabling node-based workflow creation for video generation.

### ComfyUI Node Support

| Task | Node Type | Status | Documentation |
|------|-----------|--------|---------------|
| Text-to-Video | T2V Nodes | ✅ Available | ComfyUI Examples |
| Image-to-Video | I2V Nodes | ✅ Available | ComfyUI Examples |
| Video Editing | VACE Nodes | ✅ Available | ComfyUI Integration |
| First-Last-Frame | FLF2V Nodes | 🔄 In Progress | Planned |

ComfyUI integration allows users to create complex workflows by connecting nodes visually, combining Wan2.1 models with other image and video processing tools.

Sources: [README.md:34](), [README.md:76]()

## Interface Selection Guidelines

### Use Case Recommendations

| Use Case | Recommended Interface | Advantages |
|----------|----------------------|------------|
| Batch Processing | Command Line Interface | Scriptable, multi-GPU support, parameter control |
| Interactive Experimentation | Gradio Web Interfaces | User-friendly, real-time feedback, prompt enhancement |
| Programmatic Integration | Diffusers Pipeline | Pythonic API, HuggingFace ecosystem, customizable |
| Visual Workflow Creation | ComfyUI | Node-based, visual workflow, extensible |
| Production Deployment | Command Line + Diffusers | Scalable, automated, performance optimized |

### Performance Considerations

- **Single GPU**: Gradio interfaces with `offload_model=True` for memory optimization
- **Multi-GPU**: Command line interface with FSDP and USP for distributed processing
- **Consumer Hardware**: T2V-1.3B models with CPU offloading (`--t5_cpu`, `--offload_model True`)
- **High-end Hardware**: T2V-14B and I2V-14B models with full GPU utilization

Sources: [README.md:167-171](), [README.md:583-597]()

## Configuration Management

All interfaces share common configuration systems for model parameters and generation settings.

### Configuration Files and Classes

- `WAN_CONFIGS`: Model architecture configurations for different tasks
- `MAX_AREA_CONFIGS`: Resolution and area limits for different model variants
- Prompt extension configurations for `DashScopePromptExpander` and `QwenPromptExpander`

### Model Loading Pattern

```python
cfg = WAN_CONFIGS['task-model']
model = wan.WanT2V(
    config=cfg,
    checkpoint_dir=checkpoint_path,
    device_id=device_id,
    rank=rank,
    t5_fsdp=use_t5_fsdp,
    dit_fsdp=use_dit_fsdp,
    use_usp=use_usp_parallelism
)
```

This pattern is consistent across all interfaces, ensuring uniform model initialization and configuration management.

Sources: [gradio/i2v_14B_singleGPU.py:47-56](), [gradio/t2i_14B_singleGPU.py:193-202]()

---

