<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · extra page Image-to-Video Interface · fetched 2026-11-19 -->

# Image-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



## Purpose and Scope

This document covers the Gradio web interface for image-to-video generation using the Wan2.1 I2V models. The interface provides a user-friendly web-based frontend for converting static images into dynamic videos with text prompts. For information about the underlying I2V model implementation, see [Image-to-Video (WanI2V)](#6.2). For other Gradio interfaces, see [Text-to-Video Interface](#5.1.1), [First-Last-Frame-to-Video Interface](#5.1.3), and [Video Creation and Editing Interface](#5.1.4).

## Interface Overview

The Image-to-Video interface is implemented as a single-GPU Gradio application that supports both 720P and 480P resolution models. The interface allows users to upload an image, provide a text prompt describing the desired video motion, and generate animated videos from the static input.

### System Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        UI[gradio_interface]
        UPLOAD["img2vid_image (gr.Image)"]
        PROMPT["img2vid_prompt (gr.Textbox)"]
        ENHANCE["run_p_button (gr.Button)"]
        GENERATE["run_i2v_button (gr.Button)"]
        OUTPUT["result_gallery (gr.Video)"]
    end
    
    subgraph "Model Management"
        LOADER[load_model]
        MODEL_720["wan_i2v_720P (WanI2V)"]
        MODEL_480["wan_i2v_480P (WanI2V)"]
        GC[gc.collect]
    end
    
    subgraph "Processing Pipeline"
        PROMPT_ENC[prompt_enc]
        I2V_GEN[i2v_generation]
        EXPANDER[prompt_expander]
        CACHE[cache_video]
    end
    
    subgraph "Configuration"
        CONFIGS["WAN_CONFIGS['i2v-14B']"]
        MAX_AREA["MAX_AREA_CONFIGS"]
        ARGS[args]
    end
    
    UI --> UPLOAD
    UI --> PROMPT
    UI --> ENHANCE
    UI --> GENERATE
    UI --> OUTPUT
    
    ENHANCE --> PROMPT_ENC
    GENERATE --> I2V_GEN
    PROMPT_ENC --> EXPANDER
    
    LOADER --> MODEL_720
    LOADER --> MODEL_480
    LOADER --> GC
    
    I2V_GEN --> MODEL_720
    I2V_GEN --> MODEL_480
    I2V_GEN --> CACHE
    
    LOADER --> CONFIGS
    I2V_GEN --> MAX_AREA
    LOADER --> ARGS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:1-289]()

## Model Loading System

The interface implements a dynamic model loading system that supports switching between 720P and 480P resolution models. Only one model is loaded in memory at a time to optimize GPU memory usage.

### Model Loading Process

```mermaid
graph TD
    subgraph "Model Selection"
        SELECT["load_model(value)"]
        CHECK_720["value == '720P'"]
        CHECK_480["value == '480P'"]
        CHECK_NONE["value == '------'"]
    end
    
    subgraph "720P Model Path"
        CLEANUP_480["del wan_i2v_480P"]
        GC_720["gc.collect()"]
        LOAD_720["WanI2V(config=cfg, checkpoint_dir=args.ckpt_dir_720p)"]
        ASSIGN_720["wan_i2v_720P = model"]
    end
    
    subgraph "480P Model Path"
        CLEANUP_720["del wan_i2v_720P"]
        GC_480["gc.collect()"]
        LOAD_480["WanI2V(config=cfg, checkpoint_dir=args.ckpt_dir_480p)"]
        ASSIGN_480["wan_i2v_480P = model"]
    end
    
    subgraph "Configuration"
        CFG["WAN_CONFIGS['i2v-14B']"]
        PARAMS["device_id=0, rank=0, t5_fsdp=False, dit_fsdp=False, use_usp=False"]
    end
    
    SELECT --> CHECK_720
    SELECT --> CHECK_480
    SELECT --> CHECK_NONE
    
    CHECK_720 --> CLEANUP_480
    CLEANUP_480 --> GC_720
    GC_720 --> LOAD_720
    LOAD_720 --> ASSIGN_720
    
    CHECK_480 --> CLEANUP_720
    CLEANUP_720 --> GC_480
    GC_480 --> LOAD_480
    LOAD_480 --> ASSIGN_480
    
    LOAD_720 --> CFG
    LOAD_480 --> CFG
    CFG --> PARAMS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:28-84]()

The model loading function performs the following operations:

| Parameter | 720P Model | 480P Model |
|-----------|------------|------------|
| Config | `WAN_CONFIGS['i2v-14B']` | `WAN_CONFIGS['i2v-14B']` |
| Checkpoint Directory | `args.ckpt_dir_720p` | `args.ckpt_dir_480p` |
| Max Area | `MAX_AREA_CONFIGS['720*1280']` | `MAX_AREA_CONFIGS['480*832']` |
| Memory Management | Deletes 480P model | Deletes 720P model |

**Sources:** [gradio/i2v_14B_singleGPU.py:47-56](), [gradio/i2v_14B_singleGPU.py:72-81]()

## User Interface Components

The Gradio interface consists of a left panel for input controls and a right panel for video output. The interface is organized into main controls and advanced options.

### Main Controls

The primary user controls include:

- **Resolution Selector**: Dropdown with options `['------', '720P', '480P']` that triggers model loading
- **Image Upload**: `gr.Image` component for PIL image input
- **Prompt Input**: `gr.Textbox` for describing desired video motion
- **Language Selection**: `gr.Radio` with choices `["ZH", "EN"]` for prompt enhancement
- **Prompt Enhance Button**: Triggers `prompt_enc` function
- **Generate Video Button**: Triggers `i2v_generation` function

**Sources:** [gradio/i2v_14B_singleGPU.py:162-180](), [gradio/i2v_14B_singleGPU.py:214]()

### Advanced Options

The advanced options accordion contains generation parameters:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `sd_steps` | Slider | 1-1000 | 50 | Diffusion sampling steps |
| `guide_scale` | Slider | 0-20 | 5.0 | Guidance scale for prompt adherence |
| `shift_scale` | Slider | 0-10 | 5.0 | Shift scale parameter |
| `seed` | Slider | -1 to 2147483647 | -1 | Random seed for reproducibility |
| `n_prompt` | Textbox | Text | "" | Negative prompt |

**Sources:** [gradio/i2v_14B_singleGPU.py:182-213]()

## Generation Process

The video generation process involves several steps from input processing to output caching.

### Generation Pipeline

```mermaid
graph LR
    subgraph "Input Validation"
        CHECK_RES["Check resolution != '------'"]
        CHECK_IMG["Check img2vid_image is not None"]
    end
    
    subgraph "Model Selection"
        SELECT_720["resolution == '720P'"]
        SELECT_480["resolution == '480P'"]
        USE_720["wan_i2v_720P.generate()"]
        USE_480["wan_i2v_480P.generate()"]
    end
    
    subgraph "Generation Parameters"
        AREA_720["max_area=MAX_AREA_CONFIGS['720*1280']"]
        AREA_480["max_area=MAX_AREA_CONFIGS['480*832']"]
        PARAMS["shift, sampling_steps, guide_scale, n_prompt, seed"]
        OFFLOAD["offload_model=True"]
    end
    
    subgraph "Output Processing"
        CACHE_VID["cache_video(tensor=video[None])"]
        SAVE_FILE["save_file='example.mp4'"]
        VIDEO_PARAMS["fps=16, normalize=True, value_range=(-1, 1)"]
    end
    
    CHECK_RES --> SELECT_720
    CHECK_RES --> SELECT_480
    
    SELECT_720 --> USE_720
    SELECT_480 --> USE_480
    
    USE_720 --> AREA_720
    USE_480 --> AREA_480
    
    AREA_720 --> PARAMS
    AREA_480 --> PARAMS
    PARAMS --> OFFLOAD
    
    USE_720 --> CACHE_VID
    USE_480 --> CACHE_VID
    
    CACHE_VID --> SAVE_FILE
    SAVE_FILE --> VIDEO_PARAMS
```

**Sources:** [gradio/i2v_14B_singleGPU.py:101-146]()

The `i2v_generation` function handles the core generation logic:

1. **Resolution Validation**: Ensures a valid resolution is selected
2. **Model Selection**: Routes to appropriate model based on resolution
3. **Parameter Mapping**: Maps UI parameters to model generation parameters
4. **Generation Call**: Invokes `WanI2V.generate()` with specified parameters
5. **Output Caching**: Saves generated video to `example.mp4` using `cache_video`

**Sources:** [gradio/i2v_14B_singleGPU.py:114-135]()

## Prompt Enhancement

The interface includes prompt enhancement capabilities using either DashScope or local Qwen models for vision-language understanding.

### Prompt Enhancement Flow

```mermaid
graph TD
    subgraph "Enhancement Trigger"
        BUTTON["run_p_button.click()"]
        INPUTS["inputs=[img2vid_prompt, img2vid_image, tar_lang]"]
        OUTPUTS["outputs=[img2vid_prompt]"]
    end
    
    subgraph "Enhancement Function"
        PROMPT_ENC["prompt_enc(prompt, img, tar_lang)"]
        IMG_CHECK["img is None?"]
        GLOBAL_EXP["global prompt_expander"]
        CALL_EXP["prompt_expander(prompt, image=img, tar_lang=tar_lang.lower())"]
        STATUS_CHECK["prompt_output.status == False?"]
    end
    
    subgraph "Expander Types"
        DASH["DashScopePromptExpander(is_vl=True)"]
        QWEN["QwenPromptExpander(is_vl=True, device=0)"]
    end
    
    BUTTON --> INPUTS
    INPUTS --> PROMPT_ENC
    
    PROMPT_ENC --> IMG_CHECK
    IMG_CHECK -->|No| GLOBAL_EXP
    GLOBAL_EXP --> CALL_EXP
    CALL_EXP --> STATUS_CHECK
    
    STATUS_CHECK -->|False| OUTPUTS
    STATUS_CHECK -->|True| OUTPUTS
    
    GLOBAL_EXP --> DASH
    GLOBAL_EXP --> QWEN
```

**Sources:** [gradio/i2v_14B_singleGPU.py:87-98](), [gradio/i2v_14B_singleGPU.py:223-226]()

The prompt enhancement system:

1. **Image Validation**: Requires an uploaded image for vision-language processing
2. **Language Selection**: Supports Chinese (`ZH`) and English (`EN`) enhancement
3. **Expander Integration**: Uses global `prompt_expander` instance
4. **Status Handling**: Returns original prompt if enhancement fails

**Sources:** [gradio/i2v_14B_singleGPU.py:92-98]()

## Configuration and Startup

The interface requires specific command-line arguments and performs initialization in a defined sequence.

### Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir_720p` | str | None | Path to 720P model checkpoint directory |
| `--ckpt_dir_480p` | str | None | Path to 480P model checkpoint directory |
| `--prompt_extend_method` | str | "local_qwen" | Method for prompt enhancement |
| `--prompt_extend_model` | str | None | Model name for prompt enhancement |

**Sources:** [gradio/i2v_14B_singleGPU.py:242-264]()

### Initialization Sequence

```mermaid
graph TD
    subgraph "Startup Process"
        PARSE["_parse_args()"]
        VALIDATE["Assert at least one ckpt_dir specified"]
        INIT_EXP["Initialize prompt_expander"]
        CREATE_DEMO["gradio_interface()"]
        LAUNCH["demo.launch()"]
    end
    
    subgraph "Prompt Expander Setup"
        CHECK_METHOD["args.prompt_extend_method"]
        DASH_INIT["DashScopePromptExpander(model_name, is_vl=True)"]
        QWEN_INIT["QwenPromptExpander(model_name, is_vl=True, device=0)"]
    end
    
    subgraph "Server Configuration"
        SERVER_NAME["server_name='0.0.0.0'"]
        SHARE["share=False"]
        PORT["server_port=7860"]
    end
    
    PARSE --> VALIDATE
    VALIDATE --> INIT_EXP
    INIT_EXP --> CHECK_METHOD
    
    CHECK_METHOD -->|dashscope| DASH_INIT
    CHECK_METHOD -->|local_qwen| QWEN_INIT
    
    INIT_EXP --> CREATE_DEMO
    CREATE_DEMO --> LAUNCH
    
    LAUNCH --> SERVER_NAME
    LAUNCH --> SHARE
    LAUNCH --> PORT
```

**Sources:** [gradio/i2v_14B_singleGPU.py:272-288]()

The initialization process ensures:

1. **Argument Validation**: At least one checkpoint directory must be specified
2. **Prompt Expander Setup**: Configures enhancement method before interface creation
3. **Server Configuration**: Launches on all interfaces (`0.0.0.0`) on port 7860
4. **Model Loading**: Models are loaded dynamically when resolution is selected

**Sources:** [gradio/i2v_14B_singleGPU.py:267](), [gradio/i2v_14B_singleGPU.py:275-284]()

---

