<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · extra page First-Last-Frame-to-Video Interface · fetched 2026-11-19 -->

# First-Last-Frame-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/fl2v_14B_singleGPU.py](gradio/fl2v_14B_singleGPU.py)
- [wan/first_last_frame2video.py](wan/first_last_frame2video.py)

</details>



This document describes the Gradio web interface for first-last-frame-to-video generation, which enables users to create videos by providing first and last frames along with text descriptions. The interface provides an interactive way to use the `WanFLF2V` model through a web browser.

For information about the underlying first-last-frame-to-video model implementation, see [6.3](#6.3). For other Gradio interfaces, see [5.1.1](#5.1.1) for text-to-video and [5.1.2](#5.1.2) for image-to-video.

## Interface Overview

The first-last-frame-to-video interface allows users to generate videos by specifying the first and last frames of a desired video sequence. The system interpolates between these keyframes while following a text prompt to create a coherent video sequence.

```mermaid
graph TD
    subgraph "User Inputs"
        FF["First Frame Image"]
        LF["Last Frame Image"] 
        PROMPT["Text Prompt"]
        PARAMS["Generation Parameters"]
    end
    
    subgraph "Gradio Interface"
        LOAD["load_model()"]
        ENHANCE["prompt_enc()"]
        GENERATE["flf2v_generation()"]
    end
    
    subgraph "Core Model"
        WANFLF2V["WanFLF2V"]
        GENERATE_METHOD["generate()"]
    end
    
    subgraph "Output"
        VIDEO["Generated Video"]
        CACHE["cache_video()"]
    end
    
    FF --> GENERATE
    LF --> GENERATE
    PROMPT --> ENHANCE
    ENHANCE --> GENERATE
    PARAMS --> GENERATE
    
    LOAD --> WANFLF2V
    GENERATE --> WANFLF2V
    WANFLF2V --> GENERATE_METHOD
    GENERATE_METHOD --> VIDEO
    VIDEO --> CACHE
    CACHE --> VIDEO
```

**Interface Workflow Diagram**

Sources: [gradio/fl2v_14B_singleGPU.py:1-255](), [wan/first_last_frame2video.py:32-378]()

## Key Components

### Model Loading System

The interface supports loading different resolution variants of the FLF2V model:

| Resolution | Model Config | Checkpoint Directory |
|------------|--------------|---------------------|
| 720P | `WAN_CONFIGS['flf2v-14B']` | `args.ckpt_dir_720p` |

The `load_model()` function initializes the `WanFLF2V` instance with the following configuration:

```mermaid
graph LR
    subgraph "Model Initialization"
        CONFIG["WAN_CONFIGS['flf2v-14B']"]
        CKPT_DIR["args.ckpt_dir_720p"]
        DEVICE["device_id=0"]
        FSDP_DISABLED["t5_fsdp=False, dit_fsdp=False"]
        USP_DISABLED["use_usp=False"]
    end
    
    subgraph "WanFLF2V Components"
        T5["T5EncoderModel"]
        VAE["WanVAE"] 
        CLIP["CLIPModel"]
        MODEL["WanModel"]
    end
    
    CONFIG --> T5
    CONFIG --> VAE
    CONFIG --> CLIP
    CONFIG --> MODEL
    
    CKPT_DIR --> T5
    CKPT_DIR --> VAE
    CKPT_DIR --> CLIP
    CKPT_DIR --> MODEL
```

**Model Component Initialization**

Sources: [gradio/fl2v_14B_singleGPU.py:27-56](), [wan/first_last_frame2video.py:34-131]()

### Prompt Enhancement System

The interface integrates with prompt enhancement systems to improve text descriptions:

```mermaid
graph TD
    subgraph "Prompt Enhancement Options"
        DASH["DashScopePromptExpander"]
        QWEN["QwenPromptExpander"]
    end
    
    subgraph "Enhancement Input"
        PROMPT_TEXT["Original Prompt"]
        FIRST_IMG["First Frame Image"]
        LAST_IMG["Last Frame Image"] 
        LANG["Target Language (ZH/EN)"]
    end
    
    subgraph "Enhancement Process"
        PROMPT_ENC["prompt_enc()"]
        EXPANDER["prompt_expander()"]
    end
    
    PROMPT_TEXT --> PROMPT_ENC
    FIRST_IMG --> PROMPT_ENC
    LAST_IMG --> PROMPT_ENC
    LANG --> PROMPT_ENC
    
    PROMPT_ENC --> EXPANDER
    DASH --> EXPANDER
    QWEN --> EXPANDER
```

**Prompt Enhancement Architecture**

Sources: [gradio/fl2v_14B_singleGPU.py:59-71](), [gradio/fl2v_14B_singleGPU.py:242-250]()

## Generation Parameters

The interface exposes the following generation parameters:

| Parameter | Type | Range | Default | Description |
|-----------|------|-------|---------|-------------|
| `sd_steps` | Integer | 1-1000 | 50 | Number of diffusion sampling steps |
| `guide_scale` | Float | 0-20 | 5.0 | Classifier-free guidance scale |
| `shift_scale` | Float | 0-20 | 5.0 | Noise schedule shift parameter |
| `seed` | Integer | -1 to 2147483647 | -1 | Random seed (-1 for random) |
| `n_prompt` | String | - | "" | Negative prompt for content exclusion |

These parameters map directly to the `WanFLF2V.generate()` method arguments:

```mermaid
graph LR
    subgraph "Interface Parameters"
        SD_STEPS["sd_steps"]
        GUIDE_SCALE["guide_scale"]
        SHIFT_SCALE["shift_scale"]
        SEED["seed"]
        N_PROMPT["n_prompt"]
    end
    
    subgraph "WanFLF2V.generate() Arguments"
        SAMPLING_STEPS["sampling_steps"]
        GUIDE_SCALE_ARG["guide_scale"]
        SHIFT_ARG["shift"]
        SEED_ARG["seed"]
        N_PROMPT_ARG["n_prompt"]
    end
    
    SD_STEPS --> SAMPLING_STEPS
    GUIDE_SCALE --> GUIDE_SCALE_ARG
    SHIFT_SCALE --> SHIFT_ARG
    SEED --> SEED_ARG
    N_PROMPT --> N_PROMPT_ARG
```

**Parameter Mapping**

Sources: [gradio/fl2v_14B_singleGPU.py:152-180](), [gradio/fl2v_14B_singleGPU.py:85-95](), [wan/first_last_frame2video.py:133-185]()

## Video Generation Process

The core generation process in `flf2v_generation()` function follows this workflow:

```mermaid
graph TD
    subgraph "Input Processing"
        VALIDATE["Resolution Validation"]
        FRAMES["First/Last Frame Images"]
        PROMPT_FINAL["Enhanced Prompt"]
    end
    
    subgraph "Core Generation"
        WAN_GENERATE["wan_flf2v_720P.generate()"]
        MAX_AREA["MAX_AREA_CONFIGS['720*1280']"]
        OFFLOAD["offload_model=True"]
    end
    
    subgraph "Output Processing"
        VIDEO_TENSOR["Generated Video Tensor"]
        CACHE_VIDEO["cache_video()"]
        MP4_FILE["example.mp4"]
    end
    
    VALIDATE --> WAN_GENERATE
    FRAMES --> WAN_GENERATE
    PROMPT_FINAL --> WAN_GENERATE
    MAX_AREA --> WAN_GENERATE
    OFFLOAD --> WAN_GENERATE
    
    WAN_GENERATE --> VIDEO_TENSOR
    VIDEO_TENSOR --> CACHE_VIDEO
    CACHE_VIDEO --> MP4_FILE
```

**Video Generation Pipeline**

The generation process uses the following key parameters:
- `max_area=MAX_AREA_CONFIGS['720*1280']` for 720p resolution
- `fps=16` for output video framerate
- `normalize=True` with `value_range=(-1, 1)` for tensor normalization

Sources: [gradio/fl2v_14B_singleGPU.py:73-110](), [wan/first_last_frame2video.py:133-378]()

## Interface Layout

The Gradio interface is organized into two main columns:

### Left Column (Controls)
- **Resolution Selector**: Dropdown for model variant selection
- **Image Uploads**: First and last frame upload components
- **Prompt Input**: Text area for video description
- **Prompt Enhancement**: Language selection and enhancement button
- **Advanced Options**: Collapsible section with generation parameters
- **Generate Button**: Triggers video generation

### Right Column (Output)
- **Video Display**: Generated video player with 600px height

```mermaid
graph TD
    subgraph "Left Column Controls"
        RESOLUTION["gr.Dropdown(Resolution)"]
        FIRST_FRAME["gr.Image(First Frame)"]
        LAST_FRAME["gr.Image(Last Frame)"]
        PROMPT_BOX["gr.Textbox(Prompt)"]
        LANG_RADIO["gr.Radio(Language)"]
        ENHANCE_BTN["gr.Button(Prompt Enhance)"]
        ADVANCED["gr.Accordion(Advanced Options)"]
        GENERATE_BTN["gr.Button(Generate Video)"]
    end
    
    subgraph "Right Column Output"
        VIDEO_DISPLAY["gr.Video(Generated Video)"]
    end
    
    subgraph "Event Handlers"
        RESOLUTION_HANDLER["resolution.input -> load_model()"]
        ENHANCE_HANDLER["run_p_button.click -> prompt_enc()"]
        GENERATE_HANDLER["run_flf2v_button.click -> flf2v_generation()"]
    end
    
    RESOLUTION --> RESOLUTION_HANDLER
    ENHANCE_BTN --> ENHANCE_HANDLER
    GENERATE_BTN --> GENERATE_HANDLER
    
    GENERATE_HANDLER --> VIDEO_DISPLAY
```

**Interface Layout Structure**

Sources: [gradio/fl2v_14B_singleGPU.py:113-208]()

## Usage Workflow

1. **Model Loading**: Select resolution from dropdown to load the corresponding model
2. **Image Upload**: Upload first and last frame images
3. **Prompt Creation**: Enter text description and optionally enhance it
4. **Parameter Adjustment**: Configure generation parameters in advanced options
5. **Video Generation**: Click generate button to create video
6. **Result Viewing**: View generated video in the output panel

The interface automatically handles model initialization, memory management through `offload_model=True`, and video caching for efficient playback.

Sources: [gradio/fl2v_14B_singleGPU.py:1-255](), [wan/first_last_frame2video.py:32-378]()

---

