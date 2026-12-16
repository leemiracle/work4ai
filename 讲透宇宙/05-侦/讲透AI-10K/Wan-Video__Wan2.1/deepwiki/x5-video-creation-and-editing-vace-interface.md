<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · extra page Video Creation and Editing (VACE) Interface · fetched 2026-11-19 -->

# Video Creation and Editing (VACE) Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/vace.py](gradio/vace.py)

</details>



## Purpose and Scope

This document covers the VACE (Video Creation and Editing) Gradio web interface, which provides a user-friendly web application for video editing and creation tasks using the Wan2.1 VACE models. The interface supports video-to-video editing, mask-based editing, and reference image-guided video generation.

For information about the underlying VACE model implementation and architecture, see [Video Creation and Editing (WanVace)](#6.4). For other Gradio interfaces in the system, see [Gradio Web Interfaces](#5.1).

## Interface Overview

The VACE interface is implemented as a standalone Gradio application in [gradio/vace.py]() that provides comprehensive video editing capabilities. The interface supports both single-GPU (`WanVace`) and multi-GPU (`WanVaceMP`) execution modes, with configurable parallelism strategies.

### VACE Interface Architecture

```mermaid
graph TB
    subgraph "VACEInference Class Structure"
        INIT["VACEInference.__init__()"]
        CREATE_UI["VACEInference.create_ui()"]
        SET_CALLBACKS["VACEInference.set_callbacks()"]
        GENERATE_METHOD["VACEInference.generate()"]
        GALLERY_QUEUE["FixedSizeQueue.add()"]
    end
    
    subgraph "Pipeline Selection Logic"
        ARGS_MP["args.mp flag"]
        WAN_VACE["WanVace pipeline"]
        WAN_VACE_MP["WanVaceMP pipeline"]
        WAN_CONFIGS_KEY["WAN_CONFIGS[cfg.model_name]"]
    end
    
    subgraph "Gradio UI Components"
        SRC_VIDEO_COMP["self.src_video"]
        SRC_MASK_COMP["self.src_mask"]
        REF_IMAGE_COMPS["self.src_ref_image_1/2/3"]
        PROMPT_COMP["self.prompt"]
        GENERATE_BUTTON["self.generate_button"]
        OUTPUT_GALLERY_COMP["self.output_gallery"]
    end
    
    subgraph "Generation Pipeline Methods"
        PREPARE_SOURCE["pipe.prepare_source()"]
        PIPE_GENERATE["pipe.generate()"]
        IMAGEIO_WRITER["imageio.get_writer()"]
        GALLERY_UPDATE["gallery_share_data.add()"]
    end
    
    INIT --> ARGS_MP
    ARGS_MP --> WAN_VACE
    ARGS_MP --> WAN_VACE_MP
    WAN_CONFIGS_KEY --> WAN_VACE
    WAN_CONFIGS_KEY --> WAN_VACE_MP
    
    CREATE_UI --> SRC_VIDEO_COMP
    CREATE_UI --> SRC_MASK_COMP
    CREATE_UI --> REF_IMAGE_COMPS
    CREATE_UI --> PROMPT_COMP
    CREATE_UI --> GENERATE_BUTTON
    CREATE_UI --> OUTPUT_GALLERY_COMP
    
    SET_CALLBACKS --> GENERATE_METHOD
    GENERATE_METHOD --> PREPARE_SOURCE
    PREPARE_SOURCE --> PIPE_GENERATE
    PIPE_GENERATE --> IMAGEIO_WRITER
    IMAGEIO_WRITER --> GALLERY_UPDATE
    GALLERY_UPDATE --> GALLERY_QUEUE
```

Sources: [gradio/vace.py:40-287]()

## Key Components

### VACEInference Class

The `VACEInference` class [gradio/vace.py:40-287]() serves as the main controller for the VACE interface, managing model initialization, UI creation, and generation workflows.

#### VACEInference Class Structure and Methods

```mermaid
graph TB
    subgraph "VACEInference.__init__() Logic"
        INIT_START["VACEInference.__init__()"]
        CFG_PARAM["cfg parameter"]
        SKIP_LOAD_CHECK["skip_load check"]
        ARGS_MP_CHECK["args.mp conditional"]
        WAN_VACE_INIT["WanVace(config=WAN_CONFIGS[cfg.model_name])"]
        WAN_VACE_MP_INIT["WanVaceMP(config=WAN_CONFIGS[cfg.model_name])"]
        GALLERY_QUEUE_INIT["FixedSizeQueue(gallery_share_limit)"]
    end
    
    subgraph "UI Component Creation"
        CREATE_UI_METHOD["create_ui()"]
        GR_VIDEO_SRC["gr.Video(label='src_video')"]
        GR_VIDEO_MASK["gr.Video(label='src_mask')"]
        GR_IMAGE_REF["gr.Image(label='src_ref_image_1/2/3')"]
        GR_TEXTBOX_PROMPT["gr.Textbox(placeholder='positive_prompt_input')"]
        GR_SLIDER_PARAMS["gr.Slider(label='shift_scale/sample_steps/etc')"]
        GR_BUTTON_GENERATE["gr.Button(value='Run')"]
        GR_GALLERY_OUTPUT["gr.Gallery(label='output_gallery')"]
    end
    
    subgraph "Event Handling"
        SET_CALLBACKS_METHOD["set_callbacks()"]
        GENERATE_BUTTON_CLICK["generate_button.click()"]
        REFRESH_BUTTON_CLICK["refresh_button.click()"]
        GEN_INPUTS_LIST["gen_inputs list"]
        GEN_OUTPUTS_LIST["gen_outputs list"]
    end
    
    INIT_START --> CFG_PARAM
    CFG_PARAM --> SKIP_LOAD_CHECK
    SKIP_LOAD_CHECK --> ARGS_MP_CHECK
    ARGS_MP_CHECK --> WAN_VACE_INIT
    ARGS_MP_CHECK --> WAN_VACE_MP_INIT
    INIT_START --> GALLERY_QUEUE_INIT
    
    CREATE_UI_METHOD --> GR_VIDEO_SRC
    CREATE_UI_METHOD --> GR_VIDEO_MASK
    CREATE_UI_METHOD --> GR_IMAGE_REF
    CREATE_UI_METHOD --> GR_TEXTBOX_PROMPT
    CREATE_UI_METHOD --> GR_SLIDER_PARAMS
    CREATE_UI_METHOD --> GR_BUTTON_GENERATE
    CREATE_UI_METHOD --> GR_GALLERY_OUTPUT
    
    SET_CALLBACKS_METHOD --> GENERATE_BUTTON_CLICK
    SET_CALLBACKS_METHOD --> REFRESH_BUTTON_CLICK
    SET_CALLBACKS_METHOD --> GEN_INPUTS_LIST
    SET_CALLBACKS_METHOD --> GEN_OUTPUTS_LIST
```

Sources: [gradio/vace.py:40-69](), [gradio/vace.py:70-209](), [gradio/vace.py:267-286]()

### Gallery Management

The interface uses a `FixedSizeQueue` class [gradio/vace.py:22-37]() to manage the output gallery, maintaining a limited history of generated videos:

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `add(item)` | Add new video to gallery | [gradio/vace.py:28-31]() |
| `get()` | Retrieve current gallery | [gradio/vace.py:33-34]() |
| `max_size` | Gallery size limit | [gradio/vace.py:24-26]() |

## Input Components

### Video and Mask Inputs

The interface provides primary video editing inputs through Gradio Video components:

- **Source Video** (`src_video`): Main video input for editing [gradio/vace.py:78-82]()
- **Source Mask** (`src_mask`): Mask video defining edit regions [gradio/vace.py:84-88]()

### Reference Images

Up to three reference images can be provided to guide the generation process:

- `src_ref_image_1`, `src_ref_image_2`, `src_ref_image_3` [gradio/vace.py:93-119]()
- Images are filtered to exclude `None` values during processing [gradio/vace.py:218-221]()

### Text Prompts

Text guidance is provided through two prompt inputs:

- **Positive Prompt** (`prompt`): Description of desired video content [gradio/vace.py:122-130]()
- **Negative Prompt** (`negative_prompt`): Content to avoid, with default from model config [gradio/vace.py:131-141]()

## Generation Parameters

The interface exposes key generation parameters through Gradio sliders:

| Parameter | Range | Default | Purpose |
|-----------|-------|---------|---------|
| `shift_scale` | 0.0-100.0 | 16.0 | Controls generation shift scaling |
| `sample_steps` | 1-100 | 25 | Number of denoising steps |
| `context_scale` | 0.0-2.0 | 1.0 | Context attention scaling |
| `guide_scale` | 1-10 | 5.0 | Classifier-free guidance strength |
| `infer_seed` | -1-10000000 | 2025 | Random seed for reproducibility |

Sources: [gradio/vace.py:146-175]()

### Advanced Parameters

Resolution and timing parameters are configurable in an accordion section [gradio/vace.py:177-192]():

- `output_height`: Video height (default 720)
- `output_width`: Video width (default 1280)  
- `frame_rate`: Output FPS (default 16)
- `num_frames`: Total frame count (default 81)

## Generation Workflow

### VACEInference.generate() Method Implementation

```mermaid
graph TD
    subgraph "Input Parameter Processing"
        GENERATE_METHOD_START["VACEInference.generate()"]
        INT_CONVERSIONS["int(output_height), int(output_width), int(frame_rate), int(num_frames)"]
        SRC_REF_IMAGES_FILTER["[x for x in [src_ref_image_1, src_ref_image_2, src_ref_image_3] if x is not None]"]
    end
    
    subgraph "Source Preparation Pipeline"
        PIPE_PREPARE_SOURCE["self.pipe.prepare_source()"]
        SIZE_CONFIGS_LOOKUP["SIZE_CONFIGS[f'{output_width}*{output_height}']"]
        DEVICE_ASSIGNMENT["device=self.pipe.device"]
    end
    
    subgraph "Generation Process"
        PIPE_GENERATE_CALL["self.pipe.generate()"]
        GENERATION_PARAMS["prompt, src_video, src_mask, src_ref_images, size, context_scale, shift, sampling_steps, guide_scale, n_prompt, seed, offload_model"]
    end
    
    subgraph "Video Output Processing"
        TORCH_CLAMP["torch.clamp(video / 2 + 0.5, min=0.0, max=1.0)"]
        TENSOR_PERMUTE["permute(1, 2, 3, 0)"]
        NUMPY_CONVERSION["cpu().numpy().astype(np.uint8)"]
        IMAGEIO_WRITER["imageio.get_writer()"]
        WRITER_CODEC["fps=frame_rate, codec='libx264', quality=8"]
        GALLERY_SHARE_DATA_ADD["self.gallery_share_data.add(video_path)"]
    end
    
    GENERATE_METHOD_START --> INT_CONVERSIONS
    GENERATE_METHOD_START --> SRC_REF_IMAGES_FILTER
    INT_CONVERSIONS --> PIPE_PREPARE_SOURCE
    SRC_REF_IMAGES_FILTER --> PIPE_PREPARE_SOURCE
    PIPE_PREPARE_SOURCE --> SIZE_CONFIGS_LOOKUP
    SIZE_CONFIGS_LOOKUP --> DEVICE_ASSIGNMENT
    DEVICE_ASSIGNMENT --> PIPE_GENERATE_CALL
    PIPE_GENERATE_CALL --> GENERATION_PARAMS
    GENERATION_PARAMS --> TORCH_CLAMP
    TORCH_CLAMP --> TENSOR_PERMUTE
    TENSOR_PERMUTE --> NUMPY_CONVERSION
    NUMPY_CONVERSION --> IMAGEIO_WRITER
    IMAGEIO_WRITER --> WRITER_CODEC
    WRITER_CODEC --> GALLERY_SHARE_DATA_ADD
```

Sources: [gradio/vace.py:211-265]()

### Video Output Processing

Generated videos undergo post-processing before saving [gradio/vace.py:243-256]():

1. **Tensor Normalization**: Clamp values to [0,1] range and scale to [0,255]
2. **Format Conversion**: Convert from tensor to numpy array with proper dimensions
3. **Video Encoding**: Save using `imageio` with H.264 codec and quality settings
4. **Gallery Update**: Add to shared gallery if enabled

## Model Configuration

The interface supports multiple VACE model variants through command-line arguments:

| Argument | Purpose | Default Value |
|----------|---------|---------------|
| `--model_name` | Model variant selection | `vace-14B` |
| `--mp` | Enable multi-GPU mode | `False` |
| `--ulysses_size` | Ulysses parallelism size | 1 |
| `--ring_size` | Ring attention parallelism | 1 |
| `--ckpt_dir` | Checkpoint directory path | `models/Wan2.1-VACE-14B/` |

Sources: [gradio/vace.py:289-331]()

### Pipeline Selection Logic

The interface chooses between single-GPU and multi-GPU pipelines based on the `--mp` flag [gradio/vace.py:52-68]():

#### Pipeline Initialization Code Flow

```mermaid
graph TD
    subgraph "Pipeline Selection in __init__"
        SKIP_LOAD_CHECK["if not skip_load:"]
        ARGS_MP_CHECK["if not args.mp:"]
        WAN_VACE_CONFIG["WanVace(config=WAN_CONFIGS[cfg.model_name], checkpoint_dir=cfg.ckpt_dir)"]
        WAN_VACE_PARAMS["device_id=0, rank=0, t5_fsdp=False, dit_fsdp=False, use_usp=False"]
        WAN_VACE_MP_CONFIG["WanVaceMP(config=WAN_CONFIGS[cfg.model_name], checkpoint_dir=cfg.ckpt_dir)"]
        WAN_VACE_MP_PARAMS["use_usp=True, ulysses_size=cfg.ulysses_size, ring_size=cfg.ring_size"]
        SELF_PIPE_ASSIGN["self.pipe = "]
    end
    
    SKIP_LOAD_CHECK --> ARGS_MP_CHECK
    ARGS_MP_CHECK -->|"args.mp == False"| WAN_VACE_CONFIG
    ARGS_MP_CHECK -->|"args.mp == True"| WAN_VACE_MP_CONFIG
    WAN_VACE_CONFIG --> WAN_VACE_PARAMS
    WAN_VACE_MP_CONFIG --> WAN_VACE_MP_PARAMS
    WAN_VACE_PARAMS --> SELF_PIPE_ASSIGN
    WAN_VACE_MP_PARAMS --> SELF_PIPE_ASSIGN
```

**Pipeline Configuration Details**:

| Mode | Class | FSDP | USP | Parallelism Parameters |
|------|-------|------|-----|------------------------|
| Single-GPU | `WanVace` | `t5_fsdp=False, dit_fsdp=False` | `use_usp=False` | `device_id=0, rank=0` |
| Multi-GPU | `WanVaceMP` | Enabled | `use_usp=True` | `ulysses_size`, `ring_size` |

Sources: [gradio/vace.py:52-68]()

## Usage Example

To launch the VACE interface:

```bash
python gradio/vace.py \
    --model_name vace-14B \
    --ckpt_dir models/Wan2.1-VACE-14B/ \
    --server_port 7860 \
    --save_dir cache \
    --mp  # Enable multi-GPU if available
```

The interface will be accessible at `http://localhost:7860` with full video editing capabilities.

Sources: [gradio/vace.py:289-349]()

---

