<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 3 Quick Start · fetched 2026-11-12 -->

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md
- test_lightx2v_dora.sh

</details>



This page provides the fastest path to generating your first RGBA video with Wan-Alpha. It covers the prerequisites, introduces the two available interfaces (CLI and ComfyUI), and guides you to the appropriate detailed setup guide based on your needs.

For detailed installation instructions including dependency resolution, see [Installation](#2). For comprehensive CLI parameter reference, see [CLI Usage Guide](#4). For ComfyUI workflow customization, see [ComfyUI Integration](#5).

**Sources**: [readme.md:50-134]()

---

## Prerequisites

Before starting, ensure you have completed these requirements:

| Requirement | Description | Verification |
|------------|-------------|--------------|
| **Python 3.11** | Conda environment with Python 3.11 | `python --version` |
| **Dependencies Installed** | All packages from requirements.txt | See [Requirements](#2.1) |
| **GPU Memory** | Minimum 80GB VRAM (8x GPUs with 10GB each for distributed) | Check with `nvidia-smi` |
| **Models Downloaded** | Base model, LoRAs, and VAE checkpoints | See [Model Downloads](#2.2) |
| **Disk Space** | ~50GB for models, additional space for outputs | `df -h` |

### Required Model Checkpoints

You must download these model files before generation:

**For CLI Usage**:
- `Wan2.1-T2V-14B` directory from HuggingFace (base 14B parameter model)
- `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` (LightX2V LoRA)
- `epoch-13-1500.safetensors` (RGBA Dora LoRA)
- `decoder.bin` (Wan-Alpha VAE)

**For ComfyUI Usage** (reorganized format):
- `wan2.1_t2v_14B_fp16.safetensors` (base DiT model)
- `umt5_xxl_fp8_e4m3fn_scaled.safetensors` (T5 text encoder)
- `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` (LightX2V LoRA)
- `epoch-13-1500_changed.safetensors` (RGBA Dora LoRA, modified for ComfyUI)
- `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` (RGB VAE decoder)
- `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` (Alpha VAE decoder)

Note that ComfyUI uses a **different packaging format** with split VAE decoders and reorganized model files.

**Sources**: [readme.md:66-72](), [readme.md:103-110]()

---

## Two Generation Methods

Wan-Alpha provides two distinct interfaces for video generation, each optimized for different workflows:

### Method Comparison

| Feature | CLI (`generate_dora_lightx2v.py`) | ComfyUI Workflow |
|---------|-----------------------------------|------------------|
| **Execution** | Terminal command with `torchrun` | Visual node-based graph |
| **Best For** | Batch processing, scripting, automation | Interactive experimentation, visual workflow design |
| **Learning Curve** | Low (if familiar with command line) | Medium (requires understanding node system) |
| **Distributed Support** | Full FSDP, Ulysses parallelism | Limited (single GPU typically) |
| **Prompt Management** | Text file with multiple prompts | Single prompt per workflow execution |
| **Output Control** | Command-line arguments | Node parameters |
| **Extensibility** | Python script modification | Custom node creation |
| **Prerequisites** | Model checkpoints, prompt file | ComfyUI installation, custom nodes |

**When to use CLI**:
- Generating videos for multiple prompts in batch
- Running distributed inference across multiple GPUs
- Integrating into automated pipelines
- Debugging with precise control over parameters

**When to use ComfyUI**:
- Exploring different parameter combinations interactively
- Building complex generation workflows visually
- Sharing workflows as JSON files
- Previewing results in real-time with animated WebP

**Sources**: [readme.md:74-98](), [readme.md:99-134]()

---

## Generation Method Selection

```mermaid
flowchart TD
    START["User wants to generate<br/>RGBA video"]
    
    QUESTION{"What is your<br/>primary use case?"}
    
    CLI_PATH["CLI Method"]
    COMFY_PATH["ComfyUI Method"]
    
    CLI_SETUP["Setup: Install dependencies<br/>Download CLI model format"]
    COMFY_SETUP["Setup: Install ComfyUI<br/>Download ComfyUI model format<br/>Install custom nodes"]
    
    CLI_EXEC["Execute:<br/>torchrun --nproc_per_node=8<br/>generate_dora_lightx2v.py"]
    COMFY_EXEC["Execute:<br/>Load workflow JSON<br/>Set prompt in node<br/>Queue execution"]
    
    OUTPUT["Output:<br/>checkerboard.mp4<br/>pngs.zip in output folder"]
    
    START --> QUESTION
    
    QUESTION -->|"Batch processing<br/>Distributed inference<br/>Automation"| CLI_PATH
    QUESTION -->|"Interactive exploration<br/>Visual workflow<br/>Real-time preview"| COMFY_PATH
    
    CLI_PATH --> CLI_SETUP
    COMFY_PATH --> COMFY_SETUP
    
    CLI_SETUP --> CLI_EXEC
    COMFY_SETUP --> COMFY_EXEC
    
    CLI_EXEC --> OUTPUT
    COMFY_EXEC --> OUTPUT
```

**Diagram: Decision tree for selecting generation method based on use case**

**Sources**: [readme.md:50-134](), [generate_dora_lightx2v.py:1-398]()

---

## CLI Quick Start Overview

The CLI method uses the `generate_dora_lightx2v.py` script launched via `torchrun` for distributed execution.

### Minimal Working Example

```bash
# Create prompt file
echo "This video has a transparent background. Medium shot. A colorful parrot flying. Realistic style." > data/prompt.txt

# Run generation (8 GPUs)
torchrun --nproc_per_node=8 --master_port=29501 \
  generate_dora_lightx2v.py \
  --size 832*480 \
  --ckpt_dir "path/to/Wan2.1-T2V-14B" \
  --dit_fsdp --t5_fsdp --ulysses_size 8 \
  --vae_lora_checkpoint "path/to/decoder.bin" \
  --lora_path "path/to/epoch-13-1500.safetensors" \
  --lightx2v_path "path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
  --sample_guide_scale 1.0 \
  --frame_num 81 \
  --sample_steps 4 \
  --lora_ratio 1.0 \
  --prompt_file ./data/prompt.txt \
  --output_dir ./output
```

### Key Components Mapping

```mermaid
flowchart LR
    TORCHRUN["torchrun launcher<br/>--nproc_per_node=8"]
    SCRIPT["generate_dora_lightx2v.py"]
    
    ARGS_MODEL["Model Arguments<br/>--ckpt_dir<br/>--vae_lora_checkpoint<br/>--lora_path<br/>--lightx2v_path"]
    
    ARGS_PARALLEL["Parallelism Arguments<br/>--dit_fsdp<br/>--t5_fsdp<br/>--ulysses_size"]
    
    ARGS_SAMPLE["Sampling Arguments<br/>--sample_steps<br/>--sample_guide_scale<br/>--frame_num"]
    
    ARGS_IO["I/O Arguments<br/>--prompt_file<br/>--output_dir"]
    
    PIPELINE["WanT2V_dora_lightx2v<br/>pipeline instance"]
    
    OUTPUT_MP4["checkerboard.mp4<br/>H.264 video"]
    OUTPUT_ZIP["pngs.zip<br/>RGBA PNG frames"]
    
    TORCHRUN --> SCRIPT
    SCRIPT --> ARGS_MODEL
    SCRIPT --> ARGS_PARALLEL
    SCRIPT --> ARGS_SAMPLE
    SCRIPT --> ARGS_IO
    
    ARGS_MODEL --> PIPELINE
    ARGS_PARALLEL --> PIPELINE
    ARGS_SAMPLE --> PIPELINE
    ARGS_IO --> PIPELINE
    
    PIPELINE --> OUTPUT_MP4
    PIPELINE --> OUTPUT_ZIP
```

**Diagram: CLI generation pipeline showing code entities and data flow**

### Execution Flow

1. **Initialization** ([generate_dora_lightx2v.py:265-304]()): 
   - Parse arguments with `_parse_args()` function
   - Initialize distributed environment with `dist.init_process_group()`
   - Set up Ulysses/Ring parallelism if `--ulysses_size > 1`

2. **Pipeline Creation** ([generate_dora_lightx2v.py:318-332]()):
   - Instantiate `wan.WanT2V_dora_lightx2v` with configuration
   - Load model checkpoints specified by `--ckpt_dir`, `--vae_lora_checkpoint`, etc.

3. **Generation Loop** ([generate_dora_lightx2v.py:343-362]()):
   - Read prompts from `--prompt_file`
   - Call `wan_t2v.generate()` for each prompt
   - Returns tuple `(video_fgr, video_pha)` with RGB and alpha tensors

4. **Output Rendering** ([generate_dora_lightx2v.py:364-389]()):
   - Call `render_video()` to composite RGBA frames ([generate_dora_lightx2v.py:208-262]())
   - Save `checkerboard.mp4` with transparency visualization
   - Create `pngs.zip` archive with lossless PNG frames

**For detailed CLI documentation, see [CLI Quick Start](#3.1) and [CLI Usage Guide](#4).**

**Sources**: [generate_dora_lightx2v.py:48-398](), [test_lightx2v_dora.sh:1-13](), [readme.md:74-98]()

---

## ComfyUI Quick Start Overview

The ComfyUI method uses a visual node-based workflow editor where each component is represented as a node in a graph.

### Directory Structure

ComfyUI requires specific directory organization:

```
ComfyUI/models/
├── diffusion_models/
│   └── wan2.1_t2v_14B_fp16.safetensors
├── loras/
│   ├── epoch-13-1500_changed.safetensors
│   └── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
├── text_encoders/
│   └── umt5_xxl_fp8_e4m3fn_scaled.safetensors
└── vae/
    ├── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
    └── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors

ComfyUI/custom_nodes/
└── RGBA_save_tools.py
```

**Sources**: [readme.md:111-125]()

### Workflow Node Pipeline

```mermaid
flowchart TB
    LOAD_UNET["UNETLoader<br/>Load wan2.1_t2v_14B_fp16.safetensors"]
    LOAD_CLIP["CLIPLoader<br/>Load umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
    
    LOAD_LORA1["LoraLoaderModelOnly<br/>Apply lightx2v LoRA"]
    LOAD_LORA2["LoraLoaderModelOnly<br/>Apply epoch-13-1500_changed LoRA"]
    
    ENCODE["CLIPTextEncode<br/>Encode positive prompt"]
    
    LATENT["EmptyHunyuanLatentVideo<br/>832x480x33"]
    
    SAMPLE["KSampler<br/>steps=4, cfg=1.0"]
    
    LOAD_VAE_RGB["VAELoader<br/>wan_alpha_2.1_vae_rgb_channel"]
    LOAD_VAE_ALPHA["VAELoader<br/>wan_alpha_2.1_vae_alpha_channel"]
    
    DECODE_RGB["VAEDecode RGB"]
    DECODE_ALPHA["VAEDecode Alpha"]
    
    SAVE["SavePNGZIP_and_Preview<br/>RGBA_save_tools.py<br/>Generates animated WebP + ZIP"]
    
    LOAD_UNET --> LOAD_LORA1
    LOAD_LORA1 --> LOAD_LORA2
    LOAD_LORA2 --> SAMPLE
    
    LOAD_CLIP --> ENCODE
    ENCODE --> SAMPLE
    
    LATENT --> SAMPLE
    
    SAMPLE --> DECODE_RGB
    SAMPLE --> DECODE_ALPHA
    
    LOAD_VAE_RGB --> DECODE_RGB
    LOAD_VAE_ALPHA --> DECODE_ALPHA
    
    DECODE_RGB --> SAVE
    DECODE_ALPHA --> SAVE
```

**Diagram: ComfyUI workflow node graph showing execution order**

### Minimal Steps

1. **Install Custom Node** ([readme.md:127-129]()):
   - Copy `RGBA_save_tools.py` to `ComfyUI/custom_nodes/`
   - Restart ComfyUI to load custom node

2. **Load Workflow**:
   - Open ComfyUI web interface
   - Load `wan_alpha_t2v_14B.json` workflow file
   - All nodes will be automatically configured

3. **Set Prompt**:
   - Locate `CLIPTextEncode` node
   - Enter prompt following required format (transparent background + style + shot type + subject)

4. **Execute**:
   - Click "Queue Prompt" button
   - Monitor progress in UI
   - Preview appears as animated WebP during generation

5. **Retrieve Output**:
   - Find `pngs.zip` in ComfyUI output directory
   - Preview WebP available in UI

**For detailed ComfyUI documentation, see [ComfyUI Quick Start](#3.2) and [ComfyUI Integration](#5).**

**Sources**: [readme.md:99-134]()

---

## Prompt Requirements

Both methods require structured prompts with four mandatory components:

| Component | Purpose | Example |
|-----------|---------|---------|
| **Transparent Background** | Activates alpha channel generation | "This video has a transparent background" |
| **Visual Style** | Defines rendering aesthetic | "Realistic style", "Anime style", "3D rendering" |
| **Shot Type** | Camera framing and composition | "Close-up", "Medium shot", "Wide shot" |
| **Subject Description** | What to generate | "A colorful parrot flying" |

### Example Prompts

**Good Prompt**:
```
This video has a transparent background. Medium shot. A little girl holds a bubble wand 
and blows out colorful bubbles that float and pop in the air. Realistic style.
```

**Poor Prompt** (missing components):
```
A girl with bubbles
```
❌ Missing: transparent background mention, style, shot type

**For comprehensive prompt engineering guidance, see [Prompt Engineering](#6).**

**Sources**: [readme.md:92-97]()

---

## Expected Output

Both generation methods produce identical output formats:

### Output Files

```
output/
└── 20250130_143022/          # Timestamp folder
    ├── checkerboard.mp4      # Preview video with checkerboard background
    └── pngs.zip             # Archive of RGBA PNG frames
        ├── img_000.png
        ├── img_001.png
        └── ...               # 81 frames total (default)
```

### File Specifications

| File | Format | Purpose | Details |
|------|--------|---------|---------|
| `checkerboard.mp4` | H.264 video | Visual preview with transparency | 16 FPS, checkerboard shows transparent areas |
| `pngs.zip` | ZIP archive | Production-ready frames | Lossless RGBA PNG, 4 channels per frame |

### Frame Properties

- **Resolution**: 832×480 (default, configurable)
- **Frame Count**: 81 frames (default, must be 4n+1)
- **Duration**: ~5 seconds at 16 FPS
- **Channels**: 4 (RGB + Alpha)
- **Alpha Encoding**: 0=transparent, 255=opaque

**Sources**: [generate_dora_lightx2v.py:333-389](), [readme.md:88-90]()

---

## Generation Performance

Typical generation times and resource usage:

| Configuration | Time per Video | Memory Usage | Notes |
|---------------|----------------|--------------|-------|
| 8×GPU (FSDP + Ulysses) | ~30-60 seconds | 10GB per GPU | Recommended configuration |
| Single GPU (offload) | ~5-10 minutes | 80GB VRAM | Requires high-memory GPU |
| ComfyUI (single GPU) | ~3-8 minutes | 24GB VRAM | Depends on model offloading |

Performance factors:
- **Sampling Steps**: CLI uses 4 steps with LightX2V (default 50 without)
- **Frame Count**: 81 frames default, more frames = longer generation
- **Resolution**: 832×480 default, higher resolution = more memory/time
- **Parallelism**: Ulysses splits sequence across GPUs for faster processing

**Sources**: [readme.md:76-89](), [generate_dora_lightx2v.py:82-90]()

---

## Next Steps

Choose your preferred method and continue to the detailed guide:

- **[CLI Quick Start](#3.1)**: Complete setup and usage guide for command-line generation
- **[ComfyUI Quick Start](#3.2)**: Step-by-step visual workflow setup and execution

For advanced topics:
- **[CLI Usage Guide](#4)**: Comprehensive parameter reference and distributed execution
- **[ComfyUI Integration](#5)**: Workflow customization and custom node development
- **[Prompt Engineering](#6)**: Best practices for writing effective prompts
- **[Distributed Computing](#9)**: FSDP, Ulysses parallelism, and memory optimization

**Sources**: [readme.md:1-166]()

---

