<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.1 · page 3 Command Line Interface · fetched 2026-11-19 -->

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [tests/test.sh](tests/test.sh)

</details>



The `generate.py` script provides a comprehensive command line interface for generating images and videos using the Wan2.1 system. This interface supports all core generation tasks including text-to-video, image-to-video, first-last-frame-to-video, text-to-image, and video editing (VACE). The CLI handles both single-GPU and multi-GPU distributed processing scenarios.

For web-based interactive interfaces, see [Gradio Web Interfaces](#5.1). For programmatic usage via Python APIs, see [API Reference](#9.3).

## Overview

The CLI entry point is located at the repository root as `generate.py`. It provides a unified interface for all Wan2.1 generation tasks through the `--task` parameter, with automatic configuration loading and model initialization based on the specified task type.

## CLI Workflow Architecture

```mermaid
graph TD
    CLI["generate.py"] --> PARSE["_parse_args()"]
    PARSE --> VALIDATE["_validate_args()"]
    VALIDATE --> GENERATE["generate()"]
    
    GENERATE --> LOGGING["_init_logging()"]
    GENERATE --> DIST_SETUP["Distributed Setup"]
    GENERATE --> PROMPT_EXT["Prompt Extension"]
    GENERATE --> MODEL_INIT["Model Pipeline Creation"]
    GENERATE --> INFERENCE["Generation Inference"]
    GENERATE --> SAVE["Output Saving"]
    
    DIST_SETUP --> TORCHRUN["torch.distributed"]
    DIST_SETUP --> XFUSER["xfuser.core.distributed"]
    
    PROMPT_EXT --> DASHSCOPE["DashScopePromptExpander"]
    PROMPT_EXT --> QWEN["QwenPromptExpander"]
    
    MODEL_INIT --> WANT2V["wan.WanT2V"]
    MODEL_INIT --> WANI2V["wan.WanI2V"]
    MODEL_INIT --> WANFLF2V["wan.WanFLF2V"]
    MODEL_INIT --> WANVACE["wan.WanVace"]
    
    SAVE --> CACHE_IMAGE["cache_image()"]
    SAVE --> CACHE_VIDEO["cache_video()"]
```

Sources: [generate.py:1-588]()

## Basic Usage

### Single GPU Execution

```bash
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/checkpoints
```

### Multi-GPU Distributed Execution

```bash
torchrun --nproc_per_node=4 generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/checkpoints --dit_fsdp --t5_fsdp --ulysses_size 4
```

Sources: [generate.py:266-306](), [tests/test.sh:24-28]()

## Command Line Arguments

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--task` | str | `t2v-14B` | Task type: `t2v-1.3B`, `t2v-14B`, `t2i-14B`, `i2v-14B`, `flf2v-14B`, `vace-1.3B`, `vace-14B` |
| `--size` | str | `1280*720` | Output resolution in `width*height` format |
| `--ckpt_dir` | str | None | Path to model checkpoint directory |
| `--frame_num` | int | Auto | Number of frames to generate (4n+1 format) |
| `--save_file` | str | Auto | Output file path |

### Sampling Configuration

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--sample_solver` | str | `unipc` | Sampling solver: `unipc`, `dpm++` |
| `--sample_steps` | int | Auto | Number of sampling steps (50 for T2V, 40 for I2V) |
| `--sample_shift` | float | Auto | Sampling shift factor for flow matching |
| `--sample_guide_scale` | float | `5.0` | Classifier-free guidance scale |
| `--base_seed` | int | `-1` | Random seed for generation |

### Input Sources

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--prompt` | str | None | Text prompt for generation |
| `--image` | str | None | Input image path for I2V tasks |
| `--first_frame` | str | None | First frame image for FLF2V tasks |
| `--last_frame` | str | None | Last frame image for FLF2V tasks |
| `--src_video` | str | None | Source video for VACE tasks |
| `--src_mask` | str | None | Source mask for VACE tasks |
| `--src_ref_images` | str | None | Reference images for VACE (comma-separated) |

### Performance Optimization

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--offload_model` | bool | Auto | CPU offloading for memory optimization |
| `--ulysses_size` | int | `1` | Ulysses sequence parallelism degree |
| `--ring_size` | int | `1` | Ring attention parallelism degree |
| `--t5_fsdp` | bool | `False` | Enable FSDP for T5 text encoder |
| `--t5_cpu` | bool | `False` | Place T5 model on CPU |
| `--dit_fsdp` | bool | `False` | Enable FSDP for DiT model |

### Prompt Extension

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--use_prompt_extend` | bool | `False` | Enable prompt enhancement |
| `--prompt_extend_method` | str | `local_qwen` | Method: `dashscope`, `local_qwen` |
| `--prompt_extend_model` | str | None | Model name for prompt extension |
| `--prompt_extend_target_lang` | str | `zh` | Target language: `zh`, `en` |

Sources: [generate.py:99-251]()

## Task-Specific Usage

### Task Type to Model Class Mapping

```mermaid
graph LR
    T2V_1_3B["t2v-1.3B"] --> WANT2V_CLASS["wan.WanT2V"]
    T2V_14B["t2v-14B"] --> WANT2V_CLASS
    T2I_14B["t2i-14B"] --> WANT2V_CLASS
    I2V_14B["i2v-14B"] --> WANI2V_CLASS["wan.WanI2V"]
    FLF2V_14B["flf2v-14B"] --> WANFLF2V_CLASS["wan.WanFLF2V"]
    VACE_1_3B["vace-1.3B"] --> WANVACE_CLASS["wan.WanVace"]
    VACE_14B["vace-14B"] --> WANVACE_CLASS
    
    WANT2V_CLASS --> WAN_CONFIGS["WAN_CONFIGS"]
    WANI2V_CLASS --> WAN_CONFIGS
    WANFLF2V_CLASS --> WAN_CONFIGS
    WANVACE_CLASS --> WAN_CONFIGS
```

Sources: [generate.py:321-555]()

### Text-to-Video (T2V)

```bash
# 1.3B model
python generate.py --task t2v-1.3B --size 480*832 --ckpt_dir /path/to/t2v-1.3B

# 14B model with prompt extension
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /path/to/t2v-14B --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct"
```

Required: `--prompt` or uses default example prompt
Default sampling: 50 steps, shift=5.0

Sources: [generate.py:333-382](), [generate.py:23-31]()

### Text-to-Image (T2I)

```bash
python generate.py --task t2i-14B --size 1024*1024 --ckpt_dir /path/to/t2v-14B --frame_num 1
```

Required: `--prompt` or uses default example prompt
Constraint: `frame_num` must be 1

Sources: [generate.py:88-89](), [generate.py:32-34]()

### Image-to-Video (I2V)

```bash
python generate.py --task i2v-14B --size 832*480 --ckpt_dir /path/to/i2v-14B --image /path/to/input.jpg --prompt "Video description"
```

Required: `--image` and `--prompt`
Default sampling: 40 steps, shift=3.0 for portrait sizes

Sources: [generate.py:384-439](), [generate.py:35-40]()

### First-Last-Frame-to-Video (FLF2V)

```bash
python generate.py --task flf2v-14B --size 1280*720 --ckpt_dir /path/to/flf2v-14B --first_frame /path/to/first.png --last_frame /path/to/last.png --prompt "Animation description"
```

Required: `--first_frame`, `--last_frame`, and `--prompt`
Default sampling: shift=16

Sources: [generate.py:440-498](), [generate.py:41-48]()

### Video Editing (VACE)

```bash
python generate.py --task vace-1.3B --size 480*832 --ckpt_dir /path/to/vace-1.3B --src_ref_images "ref1.png,ref2.png" --prompt "Edit description"
```

Required: `--src_ref_images` and `--prompt`
Optional: `--src_video`, `--src_mask`
Default sampling: shift=16

Sources: [generate.py:499-553](), [generate.py:49-60]()

## Distributed Processing

### Argument Validation Flow

```mermaid
graph TD
    ARGS["Command Arguments"] --> VALIDATE["_validate_args()"]
    VALIDATE --> TASK_CHECK["Task in WAN_CONFIGS"]
    VALIDATE --> SIZE_CHECK["Size in SUPPORTED_SIZES"]
    VALIDATE --> SAMPLING_DEFAULTS["Set Sampling Defaults"]
    VALIDATE --> FRAME_DEFAULTS["Set Frame Defaults"]
    
    SAMPLING_DEFAULTS --> STEPS_DEFAULT["sample_steps: 50 for T2V, 40 for I2V"]
    SAMPLING_DEFAULTS --> SHIFT_DEFAULT["sample_shift: 5.0 base, 3.0 I2V portrait, 16 FLF2V/VACE"]
    
    FRAME_DEFAULTS --> FRAME_CHECK["frame_num: 1 for T2I, 81 for others"]
    FRAME_CHECK --> T2I_CONSTRAINT["T2I must have frame_num=1"]
    
    VALIDATE --> SEED_RANDOM["Generate random seed if base_seed < 0"]
```

Sources: [generate.py:64-97]()

### Single vs Multi-GPU Setup

The CLI automatically detects execution environment through environment variables:

- `RANK`: Process rank in distributed setup
- `WORLD_SIZE`: Total number of processes
- `LOCAL_RANK`: Local GPU device ID

For single GPU (`WORLD_SIZE=1`):
- No distributed initialization
- `offload_model` defaults to `True`
- FSDP and context parallel options disabled

For multi-GPU (`WORLD_SIZE>1`):
- Initializes `torch.distributed` with NCCL backend
- `offload_model` defaults to `False`
- Enables FSDP and context parallel options

Sources: [generate.py:267-294]()

### Context Parallelism Integration

When `ulysses_size > 1` or `ring_size > 1`:

```python
from xfuser.core.distributed import (
    init_distributed_environment,
    initialize_model_parallel,
)
```

Validates: `ulysses_size * ring_size == world_size`

Sources: [generate.py:292-305]()

## Prompt Extension Integration

### Prompt Extension Architecture

```mermaid
graph TD
    PROMPT_EXT["--use_prompt_extend"] --> METHOD_CHOICE["--prompt_extend_method"]
    METHOD_CHOICE --> DASHSCOPE_PATH["dashscope"]
    METHOD_CHOICE --> LOCAL_QWEN_PATH["local_qwen"]
    
    DASHSCOPE_PATH --> DASHSCOPE_EXPANDER["DashScopePromptExpander"]
    LOCAL_QWEN_PATH --> QWEN_EXPANDER["QwenPromptExpander"]
    
    DASHSCOPE_EXPANDER --> VL_DETECTION["is_vl check for i2v/flf2v"]
    QWEN_EXPANDER --> VL_DETECTION
    
    VL_DETECTION --> PROMPT_PROCESSING["Prompt Processing"]
    PROMPT_PROCESSING --> BROADCAST["Distributed Broadcast"]
    BROADCAST --> ENHANCED_PROMPT["Enhanced Prompt Output"]
```

Sources: [generate.py:307-320](), [generate.py:337-357]()

### DashScope Integration

```bash
# Requires DASH_API_KEY environment variable
python generate.py --task t2v-14B --use_prompt_extend --prompt_extend_method dashscope
```

### Local Qwen Integration

```bash
# Uses local Qwen model
python generate.py --task i2v-14B --use_prompt_extend --prompt_extend_method local_qwen --prompt_extend_model "Qwen/Qwen2.5-VL-3B-Instruct"
```

Sources: [generate.py:308-319]()

## Output Management

### Automatic File Naming

When `--save_file` is not specified, the CLI generates filenames using the pattern:
```
{task}_{size}_{ulysses_size}_{ring_size}_{formatted_prompt}_{timestamp}.{ext}
```

Where:
- `task`: Task identifier (e.g., `t2v-14B`)
- `size`: Resolution with `*` replaced by `x` on Windows
- `ulysses_size`, `ring_size`: Parallelism configuration
- `formatted_prompt`: First 50 characters of prompt with spaces/slashes replaced by underscores
- `timestamp`: `YYYYMMDD_HHMMSS` format
- `ext`: `.png` for T2I tasks, `.mp4` for video tasks

### Output Processing

Images are saved using `cache_image()` with tensor normalization from `(-1, 1)` range.
Videos are saved using `cache_video()` with FPS from model configuration.

Sources: [generate.py:557-581]()

## Example Commands

### Basic Generation Examples

```bash
# Text-to-Video 14B single GPU
python generate.py --task t2v-14B --size 1280*720 --ckpt_dir /models/t2v-14B

# Image-to-Video multi-GPU with FSDP
torchrun --nproc_per_node=4 generate.py --task i2v-14B --size 832*480 --ckpt_dir /models/i2v-14B --dit_fsdp --t5_fsdp --ulysses_size 4 --image input.jpg

# First-Last-Frame-to-Video with prompt extension
python generate.py --task flf2v-14B --first_frame first.png --last_frame last.png --use_prompt_extend --prompt_extend_model "Qwen/Qwen2.5-3B-Instruct"

# VACE video editing
python generate.py --task vace-1.3B --src_ref_images "ref1.png,ref2.png" --prompt "Edit description" --ckpt_dir /models/vace-1.3B
```

Sources: [tests/test.sh:24-111]()

---

