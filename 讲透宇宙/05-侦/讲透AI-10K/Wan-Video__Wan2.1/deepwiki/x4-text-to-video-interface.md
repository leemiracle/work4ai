<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · extra page Text-to-Video Interface · fetched 2026-11-19 -->

# Text-to-Video Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gradio/t2v_1.3B_singleGPU.py](gradio/t2v_1.3B_singleGPU.py)
- [gradio/t2v_14B_singleGPU.py](gradio/t2v_14B_singleGPU.py)

</details>



This document covers the Gradio-based web interface for text-to-video generation in Wan2.1. The interface provides an interactive web application for generating videos from text prompts using the WanT2V models.

For information about other video generation interfaces, see [Image-to-Video Interface](#5.1.2), [First-Last-Frame-to-Video Interface](#5.1.3), and [Video Creation and Editing Interface](#5.1.4). For programmatic usage, see [Diffusers Integration](#5.2).

## Interface Overview

The text-to-video interface consists of two main implementations supporting different model sizes: a 1.3B parameter model and a 14B parameter model. Both interfaces share the same layout and functionality but differ in their model configurations and supported resolutions.

### Interface Layout

```mermaid
graph TB
    subgraph "User Input Panel"
        PROMPT[txt2vid_prompt<br/>"Textbox"]
        LANG[tar_lang<br/>"Radio: ZH/EN"]
        ENHANCE[run_p_button<br/>"Prompt Enhance"]
    end
    
    subgraph "Advanced Options"
        RESOLUTION[resolution<br/>"Dropdown"]
        STEPS[sd_steps<br/>"Slider: 1-1000"]
        GUIDE[guide_scale<br/>"Slider: 0-20"]
        SHIFT[shift_scale<br/>"Slider: 0-20"]
        SEED[seed<br/>"Slider: -1-2147483647"]
        NPROMPT[n_prompt<br/>"Textbox"]
    end
    
    subgraph "Generation Control"
        GENERATE[run_t2v_button<br/>"Generate Video"]
        OUTPUT[result_gallery<br/>"Video Display"]
    end
    
    PROMPT --> ENHANCE
    ENHANCE --> PROMPT
    GENERATE --> OUTPUT
    
    PROMPT --> GENERATE
    RESOLUTION --> GENERATE
    STEPS --> GENERATE
    GUIDE --> GENERATE
    SHIFT --> GENERATE
    SEED --> GENERATE
    NPROMPT --> GENERATE
```

Sources: [gradio/t2v_1.3B_singleGPU.py:75-135](), [gradio/t2v_14B_singleGPU.py:75-135]()

## Model Variants

The interface supports two model variants with different capabilities and resource requirements:

| Model | Resolution Options | Default Guide Scale | Default Shift Scale | Configuration |
|-------|-------------------|-------------------|-------------------|---------------|
| T2V-1.3B | 480×832, 832×480, 624×624, 704×544, 544×704 | 6.0 | 8.0 | `WAN_CONFIGS['t2v-1.3B']` |
| T2V-14B | 720×1280, 1280×720, 960×960, 1088×832, 832×1088, 480×832, 832×480, 624×624, 704×544, 544×704 | 5.0 | 5.0 | `WAN_CONFIGS['t2v-14B']` |

Sources: [gradio/t2v_1.3B_singleGPU.py:88-97](), [gradio/t2v_14B_singleGPU.py:88-96](), [gradio/t2v_1.3B_singleGPU.py:195](), [gradio/t2v_14B_singleGPU.py:193]()

## Generation Parameters

### Core Parameters

| Parameter | Type | Range | Default | Description |
|-----------|------|--------|---------|-------------|
| `txt2vid_prompt` | Text | - | - | Primary text prompt for video generation |
| `resolution` | Dropdown | Model-specific | Varies | Output video resolution (Width×Height) |
| `sd_steps` | Slider | 1-1000 | 50 | Number of diffusion sampling steps |
| `guide_scale` | Slider | 0-20 | Model-specific | Classifier-free guidance scale |
| `shift_scale` | Slider | 0-20 | Model-specific | Shift parameter for sampling |
| `seed` | Slider | -1-2147483647 | -1 | Random seed for reproducibility |
| `n_prompt` | Text | - | - | Negative prompt to avoid unwanted content |

### Prompt Enhancement Parameters

| Parameter | Type | Options | Default | Description |
|-----------|------|---------|---------|-------------|
| `tar_lang` | Radio | ZH, EN | ZH | Target language for prompt enhancement |
| `prompt_extend_method` | CLI Arg | dashscope, local_qwen | local_qwen | Method for prompt enhancement |
| `prompt_extend_model` | CLI Arg | String | None | Specific model for prompt enhancement |

Sources: [gradio/t2v_1.3B_singleGPU.py:35-50](), [gradio/t2v_14B_singleGPU.py:35-50](), [gradio/t2v_1.3B_singleGPU.py:162-172]()

## Code Architecture

### Component Interaction Flow

```mermaid
graph TB
    subgraph "Interface Layer"
        GRADIO[gradio_interface<br/>"gr.Blocks"]
        PROMPT_FUNC[prompt_enc<br/>"Function"]
        GEN_FUNC[t2v_generation<br/>"Function"]
    end
    
    subgraph "Model Layer"
        EXPANDER[prompt_expander<br/>"Global Variable"]
        WAN_T2V[wan_t2v<br/>"Global Variable"]
        DASHSCOPE[DashScopePromptExpander]
        QWEN[QwenPromptExpander]
        WANT2V_CLASS[wan.WanT2V]
    end
    
    subgraph "Utilities"
        CACHE[cache_video<br/>"Function"]
        CONFIGS[WAN_CONFIGS<br/>"Dict"]
    end
    
    GRADIO --> PROMPT_FUNC
    GRADIO --> GEN_FUNC
    PROMPT_FUNC --> EXPANDER
    GEN_FUNC --> WAN_T2V
    
    EXPANDER --> DASHSCOPE
    EXPANDER --> QWEN
    WAN_T2V --> WANT2V_CLASS
    
    GEN_FUNC --> CACHE
    WANT2V_CLASS --> CONFIGS
```

Sources: [gradio/t2v_1.3B_singleGPU.py:21-22](), [gradio/t2v_1.3B_singleGPU.py:183-204](), [gradio/t2v_1.3B_singleGPU.py:52-60]()

### Initialization Process

The interface follows a two-step initialization process:

1. **Prompt Expander Initialization** - Sets up either `DashScopePromptExpander` or `QwenPromptExpander` based on command-line arguments
2. **Model Initialization** - Loads the appropriate WanT2V model configuration with single-GPU settings

```mermaid
graph LR
    subgraph "Step 1: Prompt Expander"
        ARGS[Command Args]
        DASHSCOPE_INIT[DashScopePromptExpander]
        QWEN_INIT[QwenPromptExpander]
    end
    
    subgraph "Step 2: Model Loading"
        CONFIG[WAN_CONFIGS]
        WANT2V_INIT[wan.WanT2V]
        DEVICE[device_id=0]
    end
    
    subgraph "Step 3: Interface Launch"
        DEMO[gradio_interface]
        LAUNCH[demo.launch]
    end
    
    ARGS --> DASHSCOPE_INIT
    ARGS --> QWEN_INIT
    CONFIG --> WANT2V_INIT
    DEVICE --> WANT2V_INIT
    DEMO --> LAUNCH
```

Sources: [gradio/t2v_1.3B_singleGPU.py:180-206](), [gradio/t2v_14B_singleGPU.py:180-206]()

## Usage Workflow

### Basic Video Generation

1. **Input Prompt**: Enter text description in the `txt2vid_prompt` textbox
2. **Optional Enhancement**: Select target language and click "Prompt Enhance" to improve the prompt
3. **Configure Parameters**: Adjust resolution, steps, guidance, and other advanced options
4. **Generate**: Click "Generate Video" to start the generation process
5. **View Result**: Generated video appears in the `result_gallery` component

### Function Call Flow

```mermaid
sequenceDiagram
    participant User
    participant Interface
    participant PromptExpander
    participant WanT2V
    participant CacheVideo
    
    User->>Interface: Enter prompt
    User->>Interface: Click "Prompt Enhance"
    Interface->>PromptExpander: prompt_enc(prompt, tar_lang)
    PromptExpander-->>Interface: Enhanced prompt
    Interface-->>User: Updated prompt text
    
    User->>Interface: Click "Generate Video"
    Interface->>WanT2V: t2v_generation(params)
    WanT2V->>WanT2V: generate(prompt, size, shift, etc.)
    WanT2V-->>Interface: Generated video tensor
    Interface->>CacheVideo: cache_video(tensor, "example.mp4")
    CacheVideo-->>Interface: Saved video file
    Interface-->>User: Display video
```

Sources: [gradio/t2v_1.3B_singleGPU.py:26-32](), [gradio/t2v_1.3B_singleGPU.py:35-60](), [gradio/t2v_1.3B_singleGPU.py:134-148]()

## Command-Line Usage

Both interfaces support command-line arguments for configuration:

```bash
# Using 1.3B model
python gradio/t2v_1.3B_singleGPU.py --ckpt_dir /path/to/models --prompt_extend_method local_qwen

# Using 14B model  
python gradio/t2v_14B_singleGPU.py --ckpt_dir /path/to/models --prompt_extend_method dashscope --prompt_extend_model qwen-max
```

### Command-Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ckpt_dir` | String | "cache" | Path to checkpoint directory |
| `--prompt_extend_method` | Choice | "local_qwen" | Method for prompt enhancement |
| `--prompt_extend_model` | String | None | Specific model for prompt enhancement |

Sources: [gradio/t2v_1.3B_singleGPU.py:154-176](), [gradio/t2v_14B_singleGPU.py:154-176]()

## Technical Implementation Details

### Model Configuration

The interface uses single-GPU configuration with the following parameters:
- `device_id=0` - Uses first GPU
- `rank=0` - Single process rank
- `t5_fsdp=False` - No FSDP for T5 encoder
- `dit_fsdp=False` - No FSDP for diffusion transformer
- `use_usp=False` - No unified sequence parallelism

### Video Output

Generated videos are cached using the `cache_video` utility with these specifications:
- **Format**: MP4
- **FPS**: 16
- **Normalization**: True with value range (-1, 1)
- **File**: "example.mp4"

Sources: [gradio/t2v_1.3B_singleGPU.py:194-204](), [gradio/t2v_1.3B_singleGPU.py:52-60]()

---

