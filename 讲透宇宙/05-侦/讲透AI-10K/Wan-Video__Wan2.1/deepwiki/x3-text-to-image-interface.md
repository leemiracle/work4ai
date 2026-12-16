<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · extra page Text-to-Image Interface · fetched 2026-11-19 -->

# Text-to-Image Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/i2v_14B_singleGPU.py](gradio/i2v_14B_singleGPU.py)
- [gradio/t2i_14B_singleGPU.py](gradio/t2i_14B_singleGPU.py)

</details>



This document covers the Gradio web interface for text-to-image generation using the Wan2.1 system. The interface provides an interactive web-based environment for generating images from text prompts using the 14B parameter model variant.

For information about other generation tasks, see [Text-to-Video Interface](#5.1.1), [Image-to-Video Interface](#5.1.2), and [Video Creation and Editing Interface](#5.1.4). For programmatic access to image generation capabilities, see [Core Generation Models](#6).

## Interface Overview

The text-to-image interface is implemented as a single-GPU Gradio application that leverages the `WanT2V` model configured for image generation. The interface provides prompt enhancement capabilities and comprehensive parameter controls for fine-tuning generation results.

### System Architecture

```mermaid
graph TB
    subgraph "Web Interface Layer"
        UI[gradio_interface]
        PROMPT_INPUT[txt2img_prompt]
        PARAMS[resolution, sd_steps, guide_scale]
        GENERATE_BTN[run_t2i_button]
        ENHANCE_BTN[run_p_button]
        RESULT[result_gallery]
    end
    
    subgraph "Processing Layer"
        PROMPT_ENC[prompt_enc]
        T2I_GEN[t2i_generation]
        EXPANDER[prompt_expander]
    end
    
    subgraph "Model Layer"
        WAN_T2I[wan_t2i]
        T2I_CONFIG[WAN_CONFIGS['t2i-14B']]
        WAN_T2V[wan.WanT2V]
    end
    
    subgraph "Output Layer"
        CACHE_IMAGE[cache_image]
        OUTPUT_FILE["example.png"]
    end
    
    UI --> PROMPT_INPUT
    UI --> PARAMS
    UI --> GENERATE_BTN
    UI --> ENHANCE_BTN
    UI --> RESULT
    
    ENHANCE_BTN --> PROMPT_ENC
    GENERATE_BTN --> T2I_GEN
    PROMPT_ENC --> EXPANDER
    T2I_GEN --> WAN_T2I
    
    WAN_T2I --> WAN_T2V
    WAN_T2V --> T2I_CONFIG
    
    T2I_GEN --> CACHE_IMAGE
    CACHE_IMAGE --> OUTPUT_FILE
    OUTPUT_FILE --> RESULT
```

Sources: [gradio/t2i_14B_singleGPU.py:1-207]()

### Component Interaction Flow

```mermaid
sequenceDiagram
    participant User
    participant gradio_interface
    participant prompt_enc
    participant t2i_generation
    participant wan_t2i
    participant cache_image
    
    User->>gradio_interface: "Enter text prompt"
    User->>gradio_interface: "Click Prompt Enhance"
    gradio_interface->>prompt_enc: "prompt, tar_lang"
    prompt_enc->>prompt_expander: "Enhanced prompt request"
    prompt_expander-->>prompt_enc: "Enhanced prompt text"
    prompt_enc-->>gradio_interface: "Updated prompt"
    
    User->>gradio_interface: "Click Generate Image"
    gradio_interface->>t2i_generation: "prompt, resolution, parameters"
    t2i_generation->>wan_t2i: "generate(prompt, size, frame_num=1)"
    wan_t2i-->>t2i_generation: "Generated image tensor"
    t2i_generation->>cache_image: "tensor, save_file='example.png'"
    cache_image-->>t2i_generation: "example.png"
    t2i_generation-->>gradio_interface: "example.png"
    gradio_interface-->>User: "Display generated image"
```

Sources: [gradio/t2i_14B_singleGPU.py:134-146](), [gradio/t2i_14B_singleGPU.py:26-32](), [gradio/t2i_14B_singleGPU.py:35-61]()

## Key Features

### Prompt Enhancement Integration

The interface includes built-in prompt enhancement capabilities through the `prompt_expander` global variable, supporting both DashScope and local Qwen models:

| Enhancement Method | Configuration | Vision Support |
|-------------------|---------------|----------------|
| `dashscope` | `DashScopePromptExpander` | `is_vl=False` |
| `local_qwen` | `QwenPromptExpander` | `is_vl=False` |

The prompt enhancement is triggered via the `run_p_button` and processed by the `prompt_enc` function at [gradio/t2i_14B_singleGPU.py:26-32]().

### Resolution Options

The interface supports multiple preset resolutions configured in the dropdown at [gradio/t2i_14B_singleGPU.py:88-95]():

- `720*1280` (default)
- `1280*720`
- `960*960`
- `1088*832`
- `832*1088`
- `480*832`
- `832*480`
- `624*624`
- `704*544`
- `544*704`

### Generation Parameters

The interface exposes key generation parameters through Gradio sliders:

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| `sd_steps` | 1-1000 | 50 | Diffusion sampling steps |
| `guide_scale` | 0-20 | 5.0 | Guidance scale for prompt adherence |
| `shift_scale` | 0-10 | 5.0 | Shift parameter for generation |
| `seed` | -1 to 2147483647 | -1 | Random seed for reproducibility |

Sources: [gradio/t2i_14B_singleGPU.py:97-122]()

## Implementation Details

### Model Initialization

The interface initializes the `wan_t2i` model using the `WanT2V` class with the `t2i-14B` configuration:

```python
cfg = WAN_CONFIGS['t2i-14B']
wan_t2i = wan.WanT2V(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    device_id=0,
    rank=0,
    t5_fsdp=False,
    dit_fsdp=False,
    use_usp=False,
)
```

This configuration is found at [gradio/t2i_14B_singleGPU.py:193-202]().

### Image Generation Process

The core generation logic in `t2i_generation` function processes the input parameters and calls the model:

1. **Resolution Parsing**: Extracts width and height from resolution string at [gradio/t2i_14B_singleGPU.py:40-41]()
2. **Model Generation**: Calls `wan_t2i.generate()` with `frame_num=1` to generate a single image at [gradio/t2i_14B_singleGPU.py:42-51]()
3. **Image Caching**: Uses `cache_image` utility to save the generated tensor as PNG at [gradio/t2i_14B_singleGPU.py:53-58]()

### Model Configuration Mapping

```mermaid
graph LR
    subgraph "Configuration Flow"
        T2I_CONFIG["WAN_CONFIGS['t2i-14B']"]
        WAN_T2V_CLASS[wan.WanT2V]
        MODEL_INSTANCE[wan_t2i]
        GENERATE_METHOD[generate]
    end
    
    subgraph "Generation Parameters"
        PROMPT[txt2img_prompt]
        SIZE["(W, H)"]
        FRAME_NUM["frame_num=1"]
        SHIFT[shift_scale]
        STEPS[sd_steps]
        GUIDE[guide_scale]
        SEED[seed]
        N_PROMPT[n_prompt]
    end
    
    T2I_CONFIG --> WAN_T2V_CLASS
    WAN_T2V_CLASS --> MODEL_INSTANCE
    MODEL_INSTANCE --> GENERATE_METHOD
    
    PROMPT --> GENERATE_METHOD
    SIZE --> GENERATE_METHOD
    FRAME_NUM --> GENERATE_METHOD
    SHIFT --> GENERATE_METHOD
    STEPS --> GENERATE_METHOD
    GUIDE --> GENERATE_METHOD
    SEED --> GENERATE_METHOD
    N_PROMPT --> GENERATE_METHOD
```

Sources: [gradio/t2i_14B_singleGPU.py:193-202](), [gradio/t2i_14B_singleGPU.py:42-51]()

## Command Line Arguments

The interface accepts several command line arguments for configuration:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir` | str | "cache" | Path to model checkpoint directory |
| `--prompt_extend_method` | str | "local_qwen" | Prompt enhancement method |
| `--prompt_extend_model` | str | None | Specific model for prompt enhancement |

The argument parsing is handled by `_parse_args()` at [gradio/t2i_14B_singleGPU.py:152-174]().

## Integration with Core System

The text-to-image interface leverages several core system components:

### Model Integration

The interface uses the `WanT2V` model from the `wan` module, configured specifically for image generation through the `t2i-14B` configuration. This demonstrates the unified architecture where the same underlying model supports both video and image generation tasks.

### Utility Functions

The interface integrates with system utilities:
- `cache_image` from `wan.utils.utils` for output processing
- `DashScopePromptExpander` and `QwenPromptExpander` from `wan.utils.prompt_extend` for prompt enhancement
- `WAN_CONFIGS` from `wan.configs` for model configuration

### Launch Configuration

The interface launches on all network interfaces (`0.0.0.0`) at port 7860, making it accessible for both local and remote usage as configured at [gradio/t2i_14B_singleGPU.py:206]().

Sources: [gradio/t2i_14B_singleGPU.py:13-18](), [gradio/t2i_14B_singleGPU.py:192-206]()

---

