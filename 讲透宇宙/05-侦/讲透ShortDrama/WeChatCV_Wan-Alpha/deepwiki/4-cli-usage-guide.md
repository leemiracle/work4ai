<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 4 CLI Usage Guide · fetched 2026-11-12 -->

# CLI Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md
- test_lightx2v_dora.sh

</details>



This document provides comprehensive guidance on using the command-line interface for Wan-Alpha video generation through the `generate_dora_lightx2v.py` script. This interface is designed for programmatic access, batch processing, and distributed multi-GPU execution.

For interactive visual workflow creation, see [ComfyUI Integration](#5). For quick getting-started examples, see [CLI Quick Start](#3.1). For distributed execution details, see [Distributed Execution](#4.2).

## Basic Invocation Pattern

The CLI tool is invoked using PyTorch's distributed launcher `torchrun` for multi-GPU execution:

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "path/to/decoder.bin" \
    --lora_path "path/to/epoch-13-1500.safetensors" \
    --lightx2v_path "path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file ./data/prompt.txt \
    --output_dir ./output
```

For single-GPU execution, the script can be run directly without `torchrun`:

```bash
python generate_dora_lightx2v.py --ckpt_dir "..." --prompt_file "..."
```

**Sources**: [generate_dora_lightx2v.py:1-398](), [test_lightx2v_dora.sh:1-13](), [readme.md:76-91]()

## Argument Processing Flow

The following diagram shows how command-line arguments flow through the system from parsing to model initialization:

```mermaid
flowchart TB
    CLI["CLI Invocation<br/>torchrun + generate_dora_lightx2v.py"]
    PARSE["_parse_args()<br/>generate_dora_lightx2v.py:48-193"]
    VALIDATE["_validate_args()<br/>generate_dora_lightx2v.py:29-46"]
    
    subgraph "Argument Categories"
        MODEL["Model Paths<br/>--ckpt_dir<br/>--vae_lora_checkpoint<br/>--lora_path<br/>--lightx2v_path"]
        SAMPLING["Sampling Parameters<br/>--sample_steps<br/>--sample_solver<br/>--sample_shift<br/>--sample_guide_scale"]
        VIDEO["Video Parameters<br/>--size<br/>--frame_num<br/>--prompt_file"]
        DIST["Distributed Config<br/>--dit_fsdp<br/>--t5_fsdp<br/>--ulysses_size<br/>--ring_size"]
        OUTPUT["Output Settings<br/>--output_dir<br/>--save_file<br/>--base_seed"]
    end
    
    INIT["WanT2V_dora_lightx2v()<br/>wan/__init__.py"]
    GENERATE["generate() method<br/>Sampling loop execution"]
    SAVE["save_video()<br/>render_video()<br/>ZIP creation"]
    
    CLI --> PARSE
    PARSE --> MODEL
    PARSE --> SAMPLING
    PARSE --> VIDEO
    PARSE --> DIST
    PARSE --> OUTPUT
    
    MODEL --> VALIDATE
    SAMPLING --> VALIDATE
    VIDEO --> VALIDATE
    DIST --> VALIDATE
    OUTPUT --> VALIDATE
    
    VALIDATE --> INIT
    INIT --> GENERATE
    GENERATE --> SAVE
    
    style CLI fill:#f9f9f9
    style VALIDATE fill:#f9f9f9
    style INIT fill:#f9f9f9
```

**Sources**: [generate_dora_lightx2v.py:48-193](), [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:318-332]()

## Argument Categories and Code Mapping

The following diagram maps CLI argument names to their corresponding code entities and internal variables:

```mermaid
graph TB
    subgraph "CLI Arguments"
        CKPT["--ckpt_dir"]
        VAE_LORA["--vae_lora_checkpoint"]
        LORA["--lora_path"]
        LIGHTX2V["--lightx2v_path"]
        SIZE["--size"]
        FRAMES["--frame_num"]
        STEPS["--sample_steps"]
        SOLVER["--sample_solver"]
        SHIFT["--sample_shift"]
        CFG["--sample_guide_scale"]
        ULYSSES["--ulysses_size"]
        RING["--ring_size"]
        DIT_FSDP["--dit_fsdp"]
        T5_FSDP["--t5_fsdp"]
    end
    
    subgraph "Internal Variables"
        ARGS_CKPT["args.ckpt_dir"]
        ARGS_VAE["args.vae_lora_checkpoint"]
        ARGS_LORA["args.lora_path"]
        ARGS_LIGHT["args.lightx2v_path"]
        SIZE_CFG["SIZE_CONFIGS[args.size]"]
        ARGS_FRAMES["args.frame_num"]
        ARGS_STEPS["args.sample_steps"]
        ARGS_SOLVER["args.sample_solver"]
        ARGS_SHIFT["args.sample_shift"]
        ARGS_CFG["args.sample_guide_scale"]
    end
    
    subgraph "Model Initialization"
        WAN_CLASS["WanT2V_dora_lightx2v<br/>checkpoint_dir<br/>vae_lora_checkpoint<br/>lora_path<br/>lightx2v_path"]
    end
    
    subgraph "Generate Method"
        GEN_METHOD["wan_t2v.generate()<br/>size<br/>frame_num<br/>shift<br/>sample_solver<br/>sampling_steps<br/>guide_scale"]
    end
    
    CKPT --> ARGS_CKPT
    VAE_LORA --> ARGS_VAE
    LORA --> ARGS_LORA
    LIGHTX2V --> ARGS_LIGHT
    SIZE --> SIZE_CFG
    FRAMES --> ARGS_FRAMES
    STEPS --> ARGS_STEPS
    SOLVER --> ARGS_SOLVER
    SHIFT --> ARGS_SHIFT
    CFG --> ARGS_CFG
    
    ARGS_CKPT --> WAN_CLASS
    ARGS_VAE --> WAN_CLASS
    ARGS_LORA --> WAN_CLASS
    ARGS_LIGHT --> WAN_CLASS
    
    SIZE_CFG --> GEN_METHOD
    ARGS_FRAMES --> GEN_METHOD
    ARGS_STEPS --> GEN_METHOD
    ARGS_SOLVER --> GEN_METHOD
    ARGS_SHIFT --> GEN_METHOD
    ARGS_CFG --> GEN_METHOD
    
    ULYSSES -.-> WAN_CLASS
    RING -.-> WAN_CLASS
    DIT_FSDP -.-> WAN_CLASS
    T5_FSDP -.-> WAN_CLASS
```

**Sources**: [generate_dora_lightx2v.py:318-362](), [wan/configs/__init__.py]()

## Required Arguments

The following table lists all required arguments that must be specified:

| Argument | Type | Description | Code Reference |
|----------|------|-------------|----------------|
| `--ckpt_dir` | `str` | Path to Wan2.1-T2V-14B checkpoint directory containing model weights | [generate_dora_lightx2v.py:66-69]() |
| `--prompt_file` | `str` | Path to text file containing prompts, one per line | [generate_dora_lightx2v.py:142-145]() |

The script validates that `ckpt_dir` is specified at [generate_dora_lightx2v.py:31](). If not provided, it raises an assertion error.

**Sources**: [generate_dora_lightx2v.py:31](), [generate_dora_lightx2v.py:66-69](), [generate_dora_lightx2v.py:142-145]()

## Model Path Arguments

These arguments specify locations of model checkpoints and LoRA weights:

| Argument | Type | Default | Description | Usage Context |
|----------|------|---------|-------------|---------------|
| `--vae_lora_checkpoint` | `str` | `None` | Path to VAE LoRA checkpoint (decoder.bin) | Dual VAE decoder weights for RGB/Alpha channels |
| `--lora_path` | `str` | `None` | Path to RGBA Dora LoRA weights (epoch-13-1500.safetensors) | Adds alpha channel generation capability |
| `--lightx2v_path` | `str` | `None` | Path to LightX2V LoRA checkpoint | Enables 4-step distilled sampling |
| `--lora_ratio` | `float` | `0.8` | LoRA mixing ratio (0.0 to 1.0) | Controls strength of LoRA adaptation |
| `--lora_prefix` | `str` | `""` | Text prefix prepended to all prompts | Used for style conditioning |

**Example Usage**:
```bash
--vae_lora_checkpoint "/models/decoder.bin" \
--lora_path "/models/epoch-13-1500.safetensors" \
--lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
--lora_ratio 1.0
```

**Sources**: [generate_dora_lightx2v.py:71-74](), [generate_dora_lightx2v.py:128-136](), [generate_dora_lightx2v.py:180-187]()

## Video Generation Arguments

These arguments control the dimensions and characteristics of generated videos:

| Argument | Type | Default | Valid Values | Description |
|----------|------|---------|--------------|-------------|
| `--size` | `str` | `"832*480"` | See SIZE_CONFIGS | Video resolution as "width*height" |
| `--frame_num` | `int` | `81` | Must be 4n+1 | Number of frames to generate |
| `--prompt` | `str` | `None` | Any string | Single prompt (overridden by prompt_file) |
| `--n_prompt` | `str` | Default negative | Any string | Negative prompt for CFG |
| `--base_seed` | `int` | `-1` (random) | Any integer | Random seed for reproducibility |

### Valid Size Configurations

The `--size` argument must match entries in `SIZE_CONFIGS` (see [Configuration System](#8.2) for details):

```bash
--size 832*480    # Default, 16:9 aspect ratio
--size 480*832    # Portrait orientation
--size 768*768    # Square
```

### Frame Number Constraints

The `frame_num` parameter must satisfy the constraint **4n + 1** where n is a positive integer. This is required by the model's temporal architecture. Examples:
- 81 frames ≈ 5 seconds at 16 FPS (default)
- 33 frames ≈ 2 seconds
- 129 frames ≈ 8 seconds

Default values are set in [generate_dora_lightx2v.py:40-42]().

**Sources**: [generate_dora_lightx2v.py:54-64](), [generate_dora_lightx2v.py:138-155](), [generate_dora_lightx2v.py:40-42]()

## Sampling Parameters

These arguments control the diffusion sampling process:

| Argument | Type | Default | Valid Values | Description |
|----------|------|---------|--------------|-------------|
| `--sample_steps` | `int` | `50` (4 with LightX2V) | 1-100+ | Number of denoising steps |
| `--sample_solver` | `str` | `"unipc"` | `"unipc"`, `"dpm++"` | Diffusion solver algorithm |
| `--sample_shift` | `float` | `5.0` | 1.0-10.0 | Flow matching shift factor |
| `--sample_guide_scale` | `float` | `5.0` | 1.0-20.0 | Classifier-free guidance scale |

### Sampling Step Optimization

When using LightX2V LoRA (`--lightx2v_path` specified), **use 4 steps**:
```bash
--sample_steps 4 --sample_guide_scale 1.0
```

Without LightX2V, use standard 50-step sampling:
```bash
--sample_steps 50 --sample_guide_scale 5.0
```

The default for `sample_steps` is set at [generate_dora_lightx2v.py:34-35]() based on task type.

### Solver Selection

- **`unipc`**: Faster convergence, recommended for 4-step generation with LightX2V
- **`dpm++`**: Alternative solver, may produce different quality/speed tradeoffs

**Sources**: [generate_dora_lightx2v.py:157-173](), [generate_dora_lightx2v.py:34-38]()

## Distributed Computing Arguments

These arguments enable multi-GPU and distributed execution. See [Distributed Execution](#4.2) for detailed usage:

| Argument | Type | Default | Description | Constraints |
|----------|------|---------|-------------|-------------|
| `--ulysses_size` | `int` | `1` | Sequence parallelism degree | Must divide num_heads evenly |
| `--ring_size` | `int` | `1` | Ring attention parallelism degree | ulysses_size × ring_size = world_size |
| `--dit_fsdp` | `flag` | `False` | Enable FSDP for DiT model | Requires world_size > 1 |
| `--t5_fsdp` | `flag` | `False` | Enable FSDP for T5 encoder | Requires world_size > 1 |
| `--t5_cpu` | `flag` | `False` | Place T5 on CPU to save GPU memory | Can cause slower encoding |
| `--offload_model` | `bool` | Auto | Offload models to CPU between forward passes | Auto-enabled for single GPU |

### Distributed Validation

The script validates distributed arguments at [generate_dora_lightx2v.py:283-308]():

```python
# FSDP requires distributed environment
assert not (args.t5_fsdp or args.dit_fsdp) if world_size == 1

# Parallelism must match world size
assert args.ulysses_size * args.ring_size == world_size

# Ulysses must divide num_heads evenly
assert cfg.num_heads % args.ulysses_size == 0
```

**Sources**: [generate_dora_lightx2v.py:82-106](), [generate_dora_lightx2v.py:283-308]()

## Output Configuration Arguments

These arguments control where and how generated videos are saved:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--output_dir` | `str` | `"outputs"` | Directory for saving all outputs |
| `--save_file` | `str` | Auto-generated | Specific filename for output (usually auto-generated) |

### Auto-Generated Output Structure

When `save_file` is not specified, the system generates filenames automatically at [generate_dora_lightx2v.py:365-370]():

```
{output_dir}/{timestamp}/
├── checkerboard.mp4          # RGBA video with checkerboard background
└── pngs.zip                  # ZIP archive of PNG frames
```

Filename pattern: `{size}_{ulysses}_{ring}_{prompt}_{timestamp}.mov`

Example: `832x480_8_1_A_colorful_parrot_flying_20250130_143022.mov`

**Sources**: [generate_dora_lightx2v.py:175-178](), [generate_dora_lightx2v.py:365-389]()

## Execution Flow Diagram

The following diagram shows the complete execution flow from script invocation to output generation:

```mermaid
flowchart TB
    START["Script Entry<br/>generate_dora_lightx2v.py:395"]
    PARSE["Parse Arguments<br/>_parse_args()<br/>line 48-193"]
    VALIDATE["Validate Arguments<br/>_validate_args()<br/>line 29-46"]
    
    INIT_DIST["Initialize Distributed<br/>dist.init_process_group<br/>line 277-281"]
    INIT_LOG["Initialize Logging<br/>_init_logging(rank)<br/>line 196-205"]
    
    GET_ENV["Get Environment<br/>RANK, WORLD_SIZE, LOCAL_RANK<br/>line 265-268"]
    
    CHECK_DIST{{"world_size > 1?"}}
    
    SETUP_CP["Setup Context Parallel<br/>initialize_model_parallel<br/>line 292-303"]
    CHECK_CP{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    
    LOAD_CFG["Load Model Config<br/>WAN_CONFIGS['t2v-14B']<br/>line 305"]
    
    BCAST_SEED["Broadcast Seed<br/>dist.broadcast_object_list<br/>line 313-315"]
    
    CREATE_PIPE["Create Pipeline<br/>WanT2V_dora_lightx2v<br/>line 318-332"]
    
    LOAD_PROMPTS["Load Prompts<br/>open(args.prompt_file)<br/>line 343-344"]
    
    LOOP_START["For each prompt<br/>line 348"]
    
    GENERATE["Generate Video<br/>wan_t2v.generate()<br/>line 352-362"]
    
    CHECK_RANK{{"rank == 0?"}}
    
    RENDER["Render Video<br/>render_video()<br/>line 375"]
    
    SAVE_MP4["Save MP4<br/>save_video()<br/>line 378"]
    
    SAVE_ZIP["Save PNG ZIP<br/>zipfile.ZipFile<br/>line 379-388"]
    
    LOOP_END["Next prompt"]
    
    EXIT["Exit<br/>line 390"]
    
    START --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> GET_ENV
    GET_ENV --> INIT_LOG
    INIT_LOG --> CHECK_DIST
    
    CHECK_DIST -->|Yes| INIT_DIST
    CHECK_DIST -->|No| CHECK_CP
    INIT_DIST --> CHECK_CP
    
    CHECK_CP -->|Yes| SETUP_CP
    CHECK_CP -->|No| LOAD_CFG
    SETUP_CP --> LOAD_CFG
    
    LOAD_CFG --> BCAST_SEED
    BCAST_SEED --> CREATE_PIPE
    CREATE_PIPE --> LOAD_PROMPTS
    LOAD_PROMPTS --> LOOP_START
    
    LOOP_START --> GENERATE
    GENERATE --> CHECK_RANK
    
    CHECK_RANK -->|Yes| RENDER
    CHECK_RANK -->|No| LOOP_END
    
    RENDER --> SAVE_MP4
    SAVE_MP4 --> SAVE_ZIP
    SAVE_ZIP --> LOOP_END
    
    LOOP_END --> LOOP_START
    LOOP_END --> EXIT
    
    style START fill:#f9f9f9
    style GENERATE fill:#f9f9f9
    style EXIT fill:#f9f9f9
```

**Sources**: [generate_dora_lightx2v.py:264-393]()

## Common Usage Patterns

### Pattern 1: Quick Single-GPU Generation

For testing on a single GPU without distributed features:

```bash
python generate_dora_lightx2v.py \
    --ckpt_dir "/models/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "/models/decoder.bin" \
    --lora_path "/models/epoch-13-1500.safetensors" \
    --lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file "./prompts.txt" \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --output_dir "./outputs"
```

**Sources**: [readme.md:76-91](), [generate_dora_lightx2v.py:271-273]()

### Pattern 2: Multi-GPU with FSDP

For 8-GPU execution with Fully Sharded Data Parallel:

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --ckpt_dir "/models/Wan2.1-T2V-14B" \
    --dit_fsdp \
    --t5_fsdp \
    --vae_lora_checkpoint "/models/decoder.bin" \
    --lora_path "/models/epoch-13-1500.safetensors" \
    --lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file "./prompts.txt" \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --output_dir "./outputs"
```

**Sources**: [test_lightx2v_dora.sh:1-13](), [readme.md:76-91]()

### Pattern 3: Ulysses Sequence Parallelism

For long sequences with Ulysses parallelism across 8 GPUs:

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --ckpt_dir "/models/Wan2.1-T2V-14B" \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --frame_num 129 \
    --size 832*480 \
    --vae_lora_checkpoint "/models/decoder.bin" \
    --lora_path "/models/epoch-13-1500.safetensors" \
    --lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file "./prompts.txt" \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --output_dir "./outputs"
```

**Sources**: [test_lightx2v_dora.sh:1-13](), [generate_dora_lightx2v.py:290-303]()

### Pattern 4: Custom Resolution

For non-standard resolutions (portrait orientation):

```bash
python generate_dora_lightx2v.py \
    --size 480*832 \
    --frame_num 81 \
    --ckpt_dir "/models/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "/models/decoder.bin" \
    --lora_path "/models/epoch-13-1500.safetensors" \
    --lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file "./prompts.txt" \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --output_dir "./outputs"
```

**Sources**: [generate_dora_lightx2v.py:54-58](), [wan/configs/__init__.py]()

### Pattern 5: Reproducible Generation

For reproducible results with a specific seed:

```bash
python generate_dora_lightx2v.py \
    --base_seed 42 \
    --ckpt_dir "/models/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "/models/decoder.bin" \
    --lora_path "/models/epoch-13-1500.safetensors" \
    --lightx2v_path "/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --prompt_file "./prompts.txt" \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --output_dir "./outputs"
```

**Sources**: [generate_dora_lightx2v.py:152-155](), [generate_dora_lightx2v.py:44-45]()

## Argument Default Values and Validation

The following table summarizes default values and validation rules:

| Argument | Default | Validation Rule | Location |
|----------|---------|-----------------|----------|
| `sample_steps` | `50` | Set to 50 if not specified | [line 34-35]() |
| `sample_shift` | `5.0` | Set to 5.0 if not specified | [line 37-38]() |
| `frame_num` | `81` | Set to 81 if not specified | [line 40-42]() |
| `base_seed` | Random | Generated if < 0 | [line 44-45]() |
| `offload_model` | Auto | False if world_size > 1, else True | [line 271-274]() |

### Validation Logic

The `_validate_args()` function at [generate_dora_lightx2v.py:29-46]() performs these checks:
1. Ensures `ckpt_dir` is specified
2. Sets default values for unspecified parameters
3. Generates random seed if needed

Additional validation occurs during distributed setup at [generate_dora_lightx2v.py:283-308]():
1. FSDP flags require world_size > 1
2. Context parallel parameters must match world_size
3. Ulysses size must divide num_heads evenly

**Sources**: [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:271-274](), [generate_dora_lightx2v.py:283-308]()

## Prompt File Format

The `--prompt_file` argument expects a plain text file with one prompt per line. The file is read at [generate_dora_lightx2v.py:343-344]().

**Example prompt.txt**:
```
This video has a transparent background. Close-up shot. A colorful parrot flying. Realistic style.
This video has a transparent background. Medium shot. A little girl holds a bubble wand. Realistic style.
This video has a transparent background. Wide shot. A butterfly landing on a flower. Cinematic style.
```

The script processes each prompt sequentially, adding the `lora_prefix` at [generate_dora_lightx2v.py:349]().

### Prompt Requirements

According to [readme.md:92](), prompts must include:
1. **Transparent background mention**: "transparent background" or similar
2. **Visual style**: "Realistic style", "Cinematic style", etc.
3. **Shot type**: "Close-up", "Medium shot", "Wide shot", "Extreme close-up"
4. **Subject description**: Main content of the video

**Sources**: [generate_dora_lightx2v.py:343-350](), [readme.md:92-97]()

---

