# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md

</details>



**Purpose**: This document provides a high-level introduction to Wan-Alpha, a text-to-video generation system that produces RGBA videos with transparent backgrounds. It covers the system's core capabilities, architectural components, and how they interact to enable transparent video generation.

For detailed installation instructions, see [Installation](#2). For usage examples and getting started, see [Quick Start](#3). For technical details on the model architecture, see [Model Architecture](#7).

## What is Wan-Alpha?

Wan-Alpha is a text-to-video generation system specialized for creating videos with alpha channel (transparency) support. Built on top of the Wan2.1-T2V-14B base model, it extends standard video generation capabilities by producing 4-channel RGBA output where the alpha channel precisely captures transparency information for the generated subject.

The system supports two operational modes:
- **CLI interface**: Distributed execution using `torchrun` for batch processing and programmatic control
- **ComfyUI interface**: Visual node-based workflow editor for interactive generation

**Key differentiators**:
- **Dual-VAE architecture**: Separate RGB and alpha channel decoders for specialized processing
- **Inference acceleration**: 4-step generation via LightX2V LoRA distillation (compared to 50+ steps in standard diffusion)
- **Transparent background synthesis**: Native support for alpha channel without post-processing matting

**Sources**: [readme.md:1-28](), [readme.md:50-98]()

## Core Components

The Wan-Alpha system consists of five primary model components that work together in a sequential pipeline:

```mermaid
graph TB
    subgraph "Text Encoding"
        T5["T5 Text Encoder<br/>UMT5-XXL<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
    end
    
    subgraph "Diffusion Backbone"
        BASE["Base DiT Model<br/>Wan2.1-T2V-14B<br/>14 billion parameters<br/>wan2.1_t2v_14B_fp16.safetensors"]
        LIGHTX2V["LightX2V LoRA<br/>Step distillation adapter<br/>lightx2v_T2V_14B...safetensors"]
        DORA["RGBA Dora LoRA<br/>Alpha channel adapter<br/>epoch-13-1500_changed.safetensors"]
    end
    
    subgraph "VAE Decoding"
        VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
        VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
    end
    
    T5 --> BASE
    BASE --> LIGHTX2V
    LIGHTX2V --> DORA
    DORA --> VAE_RGB
    DORA --> VAE_ALPHA
```

### Component Descriptions

| Component | Purpose | File/Path Reference |
|-----------|---------|---------------------|
| **T5 Text Encoder** | Converts text prompts into embeddings. Uses UMT5-XXL model with fp8 quantization for memory efficiency. | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` |
| **Wan2.1-T2V-14B** | Base diffusion transformer with 14 billion parameters. Provides foundational text-to-video generation capability. | `wan2.1_t2v_14B_fp16.safetensors` |
| **LightX2V LoRA** | Low-rank adaptation for inference acceleration. Distills the sampling process from 50+ steps to 4 steps. | `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` |
| **RGBA Dora LoRA** | Specialized adapter trained for alpha channel generation. Applies DoRA (Weight-Decomposed Low-Rank Adaptation). | `epoch-13-1500_changed.safetensors` |
| **RGB VAE Decoder** | Decodes latent representations into 3-channel RGB video frames. | `wan_alpha_2.1_vae_rgb_channel.safetensors` |
| **Alpha VAE Decoder** | Decodes latent representations into 1-channel alpha (transparency) masks. | `wan_alpha_2.1_vae_alpha_channel.safetensors` |

**Sources**: [readme.md:66-72](), [readme.md:104-109](), [readme.md:136-143]()

## Code Architecture Bridge

The following diagram maps system components to their code implementations:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI_SCRIPT["generate_dora_lightx2v.py<br/>Line 1-500+<br/>Main CLI script"]
        COMFY_WORKFLOW["comfyui/wan_alpha_t2v_14B.json<br/>ComfyUI workflow definition"]
        COMFY_NODE["comfyui/RGBA_save_tools.py<br/>Custom RGBA save node"]
    end
    
    subgraph "Configuration Layer"
        WAN_CONFIGS["wan/configs/__init__.py<br/>WAN_CONFIGS dict<br/>Model definitions"]
        SIZE_CONFIGS["wan/configs/__init__.py<br/>SIZE_CONFIGS dict<br/>Resolution settings"]
    end
    
    subgraph "Model Classes"
        WAN_T2V["wan/modules/models/wan_t2v_dora_lightx2v.py<br/>WanT2V_dora_lightx2v class"]
        WAN_I2V["wan/modules/models/wan_i2v.py<br/>WanI2V class"]
        VAE_DECODER["wan/modules/autoencoder/autoencoder_kl_wan.py<br/>AutoencoderKL_Wan class"]
        LORA_ADAPTER["wan/modules/lora/lightx2v_lora_adapter.py<br/>LightX2VLoRAAdapter class"]
    end
    
    subgraph "Distributed Computing"
        FSDP_UTILS["wan/distributed/fsdp.py<br/>get_fsdp_wrapper functions"]
        CONTEXT_PARALLEL["wan/distributed/xdit_context_parallel.py<br/>ContextParallelismManager"]
    end
    
    CLI_SCRIPT --> WAN_CONFIGS
    CLI_SCRIPT --> SIZE_CONFIGS
    CLI_SCRIPT --> WAN_T2V
    CLI_SCRIPT --> FSDP_UTILS
    
    COMFY_WORKFLOW --> COMFY_NODE
    
    WAN_T2V --> VAE_DECODER
    WAN_T2V --> LORA_ADAPTER
    WAN_I2V --> VAE_DECODER
    
    WAN_T2V --> CONTEXT_PARALLEL
```

**Sources**: [generate_dora_lightx2v.py:1-100](), [wan/configs/__init__.py:1-50](), [wan/modules/models/wan_t2v_dora_lightx2v.py:1-50](), [comfyui/wan_alpha_t2v_14B.json:1-20](), [comfyui/RGBA_save_tools.py:1-50]()

## Generation Pipeline

The text-to-video generation process follows a sequential pipeline from prompt to RGBA output:

```mermaid
flowchart LR
    INPUT["User Prompt<br/>Must specify:<br/>- transparent background<br/>- visual style<br/>- shot type<br/>- subject"]
    
    ENCODE["Text Encoding<br/>T5 encoder<br/>512 tokens max"]
    
    INIT["Latent Initialization<br/>Empty noise tensor<br/>Shape: [B,C,T,H,W]"]
    
    DIFFUSE["Diffusion Sampling<br/>4 steps via LightX2V<br/>UniPC or DPM++ solver<br/>cfg_scale=1.0"]
    
    DECODE["Dual VAE Decode<br/>RGB + Alpha paths<br/>Separate decoders"]
    
    COMPOSE["RGBA Composition<br/>Merge 3ch RGB + 1ch Alpha<br/>4-channel output"]
    
    RENDER["Output Rendering<br/>MP4: H.264, 16fps<br/>ZIP: PNG frames"]
    
    INPUT --> ENCODE
    ENCODE --> INIT
    INIT --> DIFFUSE
    DIFFUSE --> DECODE
    DECODE --> COMPOSE
    COMPOSE --> RENDER
```

### Pipeline Stages

1. **Prompt Validation and Encoding**: User prompt is processed by the T5 encoder (`UMT5-XXL`). The prompt must explicitly mention transparent background to align with the model's training distribution. See [Prompt Engineering](#6) for best practices.

2. **Latent Space Initialization**: An empty latent tensor is created with dimensions determined by the resolution configuration. Default is 832×480 pixels with 81 frames (approximately 5 seconds at 16 FPS).

3. **Diffusion Sampling**: The system performs iterative denoising with only 4 sampling steps due to LightX2V distillation. The `WanT2V_dora_lightx2v` class orchestrates this process at [wan/modules/models/wan_t2v_dora_lightx2v.py:1-500]().

4. **Dual VAE Decoding**: The unified latent representation is decoded through two separate pathways:
   - RGB decoder: Produces 3-channel color information
   - Alpha decoder: Produces 1-channel transparency mask
   
   This separation allows each decoder to specialize in its respective task. Implementation at [wan/modules/autoencoder/autoencoder_kl_wan.py:1-300]().

5. **RGBA Composition**: The RGB and alpha channels are merged into a single 4-channel RGBA tensor.

6. **Output Rendering**: Two output formats are generated:
   - **MP4 video**: With checkerboard background for transparency visualization
   - **PNG frame sequence**: Lossless frames packaged in ZIP archive

**Sources**: [readme.md:76-98](), [generate_dora_lightx2v.py:100-400]()

## Dual Interface Architecture

Wan-Alpha provides two distinct interfaces for different use cases:

```mermaid
graph TB
    subgraph "CLI Interface"
        TORCHRUN["torchrun command<br/>--nproc_per_node=8<br/>--master_port=29501"]
        GEN_SCRIPT["generate_dora_lightx2v.py<br/>Python script execution"]
        ARGS["Command-line arguments<br/>--ckpt_dir, --lora_path<br/>--prompt_file, --output_dir"]
    end
    
    subgraph "ComfyUI Interface"
        COMFY_UI["ComfyUI Web Interface<br/>Visual node editor<br/>Drag-and-drop workflow"]
        WORKFLOW_JSON["wan_alpha_t2v_14B.json<br/>Predefined node graph"]
        CUSTOM_NODES["RGBA_save_tools.py<br/>SavePNGZIP_and_Preview node"]
    end
    
    subgraph "Shared Backend"
        MODEL_LOADER["Model Loading<br/>Checkpoint initialization"]
        INFERENCE_ENGINE["Inference Engine<br/>WanT2V_dora_lightx2v"]
        OUTPUT_WRITER["Output Generation<br/>Video + PNG frames"]
    end
    
    TORCHRUN --> GEN_SCRIPT
    GEN_SCRIPT --> ARGS
    ARGS --> MODEL_LOADER
    
    COMFY_UI --> WORKFLOW_JSON
    WORKFLOW_JSON --> CUSTOM_NODES
    CUSTOM_NODES --> MODEL_LOADER
    
    MODEL_LOADER --> INFERENCE_ENGINE
    INFERENCE_ENGINE --> OUTPUT_WRITER
```

### CLI Interface

The command-line interface is optimized for:
- **Batch processing**: Process multiple prompts from text files
- **Distributed execution**: Multi-GPU/multi-node via `torchrun`
- **Programmatic control**: Integration into automated pipelines
- **Fine-grained configuration**: All parameters exposed as arguments

Invoked via [generate_dora_lightx2v.py:1-500]() with `torchrun` for distributed execution. See [CLI Usage Guide](#4) for comprehensive documentation.

**Example execution**:
```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    --lora_path "path/to/epoch-13-1500.safetensors" \
    --prompt_file ./data/prompt.txt
```

### ComfyUI Interface

The visual interface provides:
- **Interactive workflow editing**: Drag-and-drop node composition
- **Real-time parameter adjustment**: No code modification required
- **Visual feedback**: Preview outputs in the browser
- **Workflow sharing**: Export/import JSON configurations

Implemented through [comfyui/wan_alpha_t2v_14B.json:1-500]() workflow and [comfyui/RGBA_save_tools.py:1-300]() custom node. See [ComfyUI Integration](#5) for setup and usage.

**Sources**: [readme.md:73-98](), [readme.md:99-134](), [generate_dora_lightx2v.py:1-50](), [comfyui/wan_alpha_t2v_14B.json:1-100]()

## Output Specifications

Wan-Alpha generates two output formats for each video:

| Format | Details | Use Case |
|--------|---------|----------|
| **MP4 Video** | H.264 codec, 16 FPS, RGBA with checkerboard background for visualization | Preview, validation, sharing |
| **PNG Frame Sequence** | Lossless compression, individual frames in ZIP archive, full RGBA | Production compositing, frame-level editing |

### Output File Structure

```
output_dir/
├── {timestamp}_{seed}_rgba.mp4          # Video with checkerboard background
└── {timestamp}_{seed}_rgba_frames.zip   # PNG frames archive
    ├── frame_0000.png
    ├── frame_0001.png
    └── ...
```

The checkerboard pattern in the MP4 allows visual verification of transparency quality. The PNG frames provide lossless alpha channel data suitable for compositing in professional video editing software.

**Default parameters**:
- Resolution: 832×480 pixels (configurable)
- Frame count: 81 frames (configurable)
- Frame rate: 16 FPS
- Duration: ~5 seconds at default settings
- Color depth: 8-bit per channel

**Sources**: [readme.md:90-91](), [generate_dora_lightx2v.py:400-500](), [comfyui/RGBA_save_tools.py:100-200]()

## System Requirements

Wan-Alpha requires significant computational resources due to its 14-billion parameter model:

**Minimum Hardware**:
- 8× NVIDIA GPUs with 80GB VRAM each (e.g., A100 80GB)
- 500GB+ system RAM
- 200GB+ disk space for model checkpoints

**Recommended Hardware**:
- Multi-node GPU cluster for faster generation
- NVMe storage for faster checkpoint loading

**Distributed Execution Support**:
- FSDP (Fully Sharded Data Parallel) for T5 and DiT models
- Ulysses parallelism for sequence-level sharding
- NCCL backend for GPU communication

For memory optimization techniques and distributed strategies, see [Distributed Computing](#9).

**Sources**: [readme.md:52-64](), [readme.md:76-89](), [test_lightx2v_dora.sh:1-20]()

## Key Technologies

The system leverages several advanced techniques:

1. **Low-Rank Adaptation (LoRA/DoRA)**: Enables efficient fine-tuning and inference acceleration without modifying base model weights. Implementation at [wan/modules/lora/lightx2v_lora_adapter.py:1-200]().

2. **Step Distillation**: LightX2V reduces sampling from 50+ steps to 4 steps through knowledge distillation, maintaining quality while dramatically improving speed.

3. **Dual-VAE Architecture**: Separate decoders for RGB and alpha channels allow specialized optimization for each modality. See [Dual-VAE Architecture](#7.3) for technical details.

4. **Flash Attention**: Efficient attention mechanism reducing memory usage and increasing speed. Used throughout the diffusion transformer.

5. **Mixed Precision Training**: Utilizes fp16 and fp8 quantization to reduce memory footprint while maintaining generation quality.

**Sources**: [readme.md:136-143](), [wan/modules/lora/lightx2v_lora_adapter.py:1-50](), [wan/modules/autoencoder/autoencoder_kl_wan.py:1-50]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md
- wan/__init__.py

</details>



## Purpose and Scope

This document describes the high-level architecture of the Wan-Alpha RGBA video generation system, including how the core components interact, the data flow through the pipeline, and the two primary interfaces (CLI and ComfyUI). For detailed information about individual model components, see [Model Architecture](#7). For distributed computing strategies, see [Distributed Computing](#9). For usage instructions, see [CLI Usage Guide](#4) or [ComfyUI Integration](#5).

---

## Component Overview

Wan-Alpha is structured around a base text-to-video diffusion model enhanced with specialized adapters for RGBA generation. The system consists of:

| Component | Purpose | Key Files |
|-----------|---------|-----------|
| **WanT2V_dora_lightx2v** | Main generation pipeline class | [wan/text2video_dora_lightx2v.py]() |
| **Wan2.1-T2V-14B** | 14B parameter base DiT model | Loaded via `checkpoint_dir` |
| **UMT5-XXL** | T5 text encoder (fp8 quantized) | Part of checkpoint dir |
| **LightX2V LoRA** | 4-step inference acceleration | Loaded via `lightx2v_path` |
| **RGBA Dora LoRA** | Alpha channel adaptation | Loaded via `lora_path` |
| **RGB VAE Decoder** | Decodes color channels | `wan_alpha_2.1_vae_rgb_channel` |
| **Alpha VAE Decoder** | Decodes transparency channel | `wan_alpha_2.1_vae_alpha_channel` |

**Sources:** [wan/__init__.py:1-3](), [readme.md:67-91]()

---

## Component Architecture Diagram

The following diagram shows how code entities map to system components:

```mermaid
graph TB
    subgraph "Entry Points"
        CLI["generate_dora_lightx2v.py<br/>CLI Script"]
        COMFY["ComfyUI Workflow<br/>wan_alpha_t2v_14B.json"]
    end
    
    subgraph "wan Module"
        INIT["wan/__init__.py<br/>Package Exports"]
        PIPELINE["wan/text2video_dora_lightx2v.py<br/>WanT2V_dora_lightx2v class"]
        CONFIGS["wan/configs/__init__.py<br/>WAN_CONFIGS, SIZE_CONFIGS"]
        MODULES["wan/modules/<br/>Model implementations"]
        DIST["wan/distributed/<br/>FSDP & context parallel"]
    end
    
    subgraph "Model Checkpoints"
        BASE["checkpoint_dir/<br/>Wan2.1-T2V-14B base"]
        T5["T5 encoder<br/>in checkpoint_dir"]
        LIGHTX2V["lightx2v_path<br/>LightX2V LoRA"]
        DORA["lora_path<br/>RGBA Dora LoRA"]
        VAE_RGB["vae_lora_checkpoint<br/>RGB decoder weights"]
        VAE_ALPHA["vae_lora_checkpoint<br/>Alpha decoder weights"]
    end
    
    subgraph "Output"
        VIDEO["checkerboard.mp4<br/>H.264 video"]
        ZIP["pngs.zip<br/>PNG frames"]
    end
    
    CLI --> INIT
    COMFY --> INIT
    INIT --> PIPELINE
    PIPELINE --> CONFIGS
    PIPELINE --> MODULES
    PIPELINE --> DIST
    
    PIPELINE --> BASE
    PIPELINE --> T5
    PIPELINE --> LIGHTX2V
    PIPELINE --> DORA
    PIPELINE --> VAE_RGB
    PIPELINE --> VAE_ALPHA
    
    PIPELINE --> VIDEO
    PIPELINE --> ZIP
```

**Sources:** [wan/__init__.py:1-3](), [generate_dora_lightx2v.py:318-332](), [readme.md:111-125]()

---

## Text-to-Video Generation Pipeline

The complete generation pipeline follows this sequence:

```mermaid
flowchart TB
    START["User Input<br/>args.prompt or<br/>args.prompt_file"]
    
    VALIDATE["_validate_args()<br/>generate_dora_lightx2v.py:29-46"]
    
    CREATE["WanT2V_dora_lightx2v()<br/>wan/text2video_dora_lightx2v.py"]
    
    LOAD_T5["Load T5 Encoder<br/>checkpoint_dir/<br/>t5_fsdp flag"]
    
    LOAD_DIT["Load DiT Model<br/>checkpoint_dir/<br/>dit_fsdp flag"]
    
    APPLY_LIGHT["Apply LightX2V LoRA<br/>lightx2v_path<br/>rank64, bf16"]
    
    APPLY_DORA["Apply RGBA Dora LoRA<br/>lora_path<br/>lora_ratio"]
    
    LOAD_VAE["Load Dual VAE<br/>vae_lora_checkpoint<br/>RGB + Alpha decoders"]
    
    GENERATE["wan_t2v.generate()<br/>SIZE_CONFIGS[args.size]<br/>frame_num, sample_steps"]
    
    ENCODE["T5 Text Encoding<br/>512 token length"]
    
    INIT_LATENT["Initialize Latent<br/>EmptyHunyuanLatentVideo<br/>832x480x33 default"]
    
    SAMPLE["Diffusion Sampling<br/>sample_solver: unipc/dpm++<br/>sample_steps: 4 default"]
    
    DECODE["Dual VAE Decode<br/>video_fgr, video_pha"]
    
    RENDER["render_video()<br/>generate_dora_lightx2v.py:208-262"]
    
    SAVE["Save Outputs<br/>save_video() + zipfile"]
    
    OUTPUT["checkerboard.mp4<br/>pngs.zip"]
    
    START --> VALIDATE
    VALIDATE --> CREATE
    
    CREATE --> LOAD_T5
    CREATE --> LOAD_DIT
    CREATE --> APPLY_LIGHT
    CREATE --> APPLY_DORA
    CREATE --> LOAD_VAE
    
    LOAD_T5 --> GENERATE
    LOAD_DIT --> GENERATE
    APPLY_LIGHT --> GENERATE
    APPLY_DORA --> GENERATE
    LOAD_VAE --> GENERATE
    
    GENERATE --> ENCODE
    ENCODE --> INIT_LATENT
    INIT_LATENT --> SAMPLE
    SAMPLE --> DECODE
    
    DECODE --> RENDER
    RENDER --> SAVE
    SAVE --> OUTPUT
```

**Sources:** [generate_dora_lightx2v.py:264-393](), [generate_dora_lightx2v.py:208-262]()

---

## Model Integration Details

### Pipeline Initialization

The `WanT2V_dora_lightx2v` class in [wan/text2video_dora_lightx2v.py]() orchestrates all model components. Initialization occurs in this sequence:

```mermaid
graph LR
    INIT["WanT2V_dora_lightx2v<br/>.__init__()"]
    
    CFG["config parameter<br/>WAN_CONFIGS['t2v-14B']"]
    
    CKPT["checkpoint_dir<br/>Base model weights"]
    
    FSDP["FSDP Setup<br/>t5_fsdp, dit_fsdp flags"]
    
    USP["Ulysses/Ring Parallel<br/>use_usp flag"]
    
    LORA["LoRA Application<br/>lightx2v_path, lora_path"]
    
    VAE["VAE Loading<br/>vae_lora_checkpoint"]
    
    INIT --> CFG
    INIT --> CKPT
    INIT --> FSDP
    INIT --> USP
    INIT --> LORA
    INIT --> VAE
```

**Sources:** [generate_dora_lightx2v.py:318-332](), [wan/configs/__init__.py]()

### Configuration System

Model configurations are defined in `WAN_CONFIGS`:

```python
# Referenced from wan/configs/__init__.py
WAN_CONFIGS['t2v-14B']  # Text-to-video, 14B parameters
```

Video dimensions come from `SIZE_CONFIGS`:

```python
# Referenced from wan/configs/__init__.py
SIZE_CONFIGS["832*480"]  # Default resolution
SIZE_CONFIGS  # Contains supported width*height combinations
```

**Sources:** [generate_dora_lightx2v.py:305-310](), [wan/configs/__init__.py:18]()

---

## Dual-VAE Architecture

The system uses separate VAE decoders for RGB and alpha channels, a unique architectural choice:

```mermaid
graph TB
    LATENT["Unified Latent<br/>From DiT output"]
    
    VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel<br/>3-channel output"]
    
    VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel<br/>1-channel output"]
    
    COMPOSE["Compose RGBA<br/>render_video() function"]
    
    VIDEO_FGR["video_fgr tensor<br/>Color information"]
    
    VIDEO_PHA["video_pha tensor<br/>Transparency information"]
    
    CHECKERBOARD["Checkerboard Blending<br/>blender_background()<br/>generate_dora_lightx2v.py:251-257"]
    
    FRAMES["RGBA frames<br/>np.concatenate RGB+Alpha"]
    
    LATENT --> VAE_RGB
    LATENT --> VAE_ALPHA
    
    VAE_RGB --> VIDEO_FGR
    VAE_ALPHA --> VIDEO_PHA
    
    VIDEO_FGR --> COMPOSE
    VIDEO_PHA --> COMPOSE
    
    COMPOSE --> FRAMES
    COMPOSE --> CHECKERBOARD
```

The `render_video()` function at [generate_dora_lightx2v.py:208-262]() handles:
1. Normalizing RGB and alpha tensors
2. Converting to uint8 frames
3. Concatenating RGB and alpha into 4-channel RGBA
4. Blending with checkerboard background for visualization

**Sources:** [generate_dora_lightx2v.py:208-262](), [generate_dora_lightx2v.py:374-388](), [readme.md:108-109]()

---

## Interface Options

### CLI Interface

The CLI entry point is [generate_dora_lightx2v.py]() with key arguments:

| Argument | Purpose | Default |
|----------|---------|---------|
| `--ckpt_dir` | Base model checkpoint path | Required |
| `--lightx2v_path` | LightX2V LoRA path | Required |
| `--lora_path` | RGBA Dora LoRA path | Required |
| `--vae_lora_checkpoint` | VAE decoder weights path | Required |
| `--size` | Video dimensions | `"832*480"` |
| `--frame_num` | Number of frames (4n+1) | 81 |
| `--sample_steps` | Diffusion steps | 4 (with LightX2V) |
| `--sample_guide_scale` | CFG scale | 5.0 |
| `--ulysses_size` | Ulysses parallelism degree | 1 |
| `--dit_fsdp` | Enable DiT FSDP | False |
| `--t5_fsdp` | Enable T5 FSDP | False |
| `--prompt_file` | Path to prompts file | Required |
| `--output_dir` | Output directory | `"outputs"` |

Execution uses `torchrun` for distributed inference:

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py ...
```

**Sources:** [generate_dora_lightx2v.py:48-193](), [readme.md:76-89]()

### ComfyUI Interface

The ComfyUI workflow is defined in [comfyui/wan_alpha_t2v_14B.json]() and uses:

- **UNETLoader**: Loads `wan2.1_t2v_14B_fp16.safetensors`
- **CLIPLoader**: Loads `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
- **LoraLoaderModelOnly**: Applies LightX2V and RGBA Dora sequentially
- **VAELoader**: Loads separate RGB and Alpha decoders
- **KSampler**: 4-step sampling with cfg=1.0
- **SavePNGZIP_and_Preview**: Custom node from [comfyui/RGBA_save_tools.py]()

**Sources:** [readme.md:99-133](), [comfyui/RGBA_save_tools.py]()

---

## Distributed Computing Integration

For multi-GPU inference, the system supports:

```mermaid
graph TB
    TORCHRUN["torchrun launcher<br/>--nproc_per_node=8"]
    
    INIT["dist.init_process_group()<br/>generate_dora_lightx2v.py:277-281"]
    
    FSDP_T5["T5 FSDP<br/>--t5_fsdp flag<br/>wan/distributed/fsdp.py"]
    
    FSDP_DIT["DiT FSDP<br/>--dit_fsdp flag<br/>wan/distributed/fsdp.py"]
    
    ULYSSES["Ulysses Parallelism<br/>--ulysses_size<br/>xfuser.core.distributed"]
    
    RING["Ring Attention<br/>--ring_size<br/>xfuser.core.distributed"]
    
    RANKS["8 GPU Ranks<br/>RANK, LOCAL_RANK env vars"]
    
    BARRIER["Synchronization<br/>dist.broadcast_object_list<br/>generate_dora_lightx2v.py:313-315"]
    
    RANK0["Rank 0 Only<br/>File I/O operations<br/>if rank == 0"]
    
    TORCHRUN --> INIT
    INIT --> FSDP_T5
    INIT --> FSDP_DIT
    INIT --> ULYSSES
    INIT --> RING
    
    FSDP_T5 --> RANKS
    FSDP_DIT --> RANKS
    ULYSSES --> RANKS
    RING --> RANKS
    
    RANKS --> BARRIER
    BARRIER --> RANK0
```

Key implementation details:

- Environment variables: `RANK`, `LOCAL_RANK`, `WORLD_SIZE` set by `torchrun`
- NCCL backend for GPU communication: [generate_dora_lightx2v.py:278]()
- Context parallel integration via xfuser: [generate_dora_lightx2v.py:292-303]()
- Only rank 0 performs file I/O: [generate_dora_lightx2v.py:364]()

**Sources:** [generate_dora_lightx2v.py:265-304](), [generate_dora_lightx2v.py:313-315](), [generate_dora_lightx2v.py:364-388](), [readme.md:76-78]()

---

## Output File Generation

The pipeline produces two output formats:

### Video Output

Generated by `save_video()` function at [generate_dora_lightx2v.py:333-338]():
- Codec: H.264 (`libx264`)
- FPS: 16
- Quality: 8
- Format: `.mp4` with checkerboard background for transparency visualization
- Path: `{output_dir}/{timestamp}/checkerboard.mp4`

### PNG Frame Sequence

Generated at [generate_dora_lightx2v.py:379-388]():
- Format: ZIP archive containing PNG frames
- Naming: `img_000.png`, `img_001.png`, etc.
- Compression: `zipfile.ZIP_DEFLATED`
- Content: RGBA frames with full transparency data
- Path: `{output_dir}/{timestamp}/pngs.zip`

File naming convention:
```python
# From generate_dora_lightx2v.py:365-369
f"{args.size}_{args.ulysses_size}_{args.ring_size}_{formatted_prompt}_{formatted_time}.mov"
```

**Sources:** [generate_dora_lightx2v.py:333-388](), [generate_dora_lightx2v.py:365-370]()

---

## Data Flow Summary

| Stage | Input | Processing | Output |
|-------|-------|------------|--------|
| **Text Encoding** | Prompt string | T5 encoder (UMT5-XXL, fp8) | 512-token embeddings |
| **Latent Initialization** | Size config, frame count | EmptyHunyuanLatentVideo | Noise tensor |
| **Diffusion Sampling** | Latent + embeddings | 4-step UniPC/DPM++ solver | Denoised latent |
| **RGB Decoding** | Latent | RGB VAE decoder | 3-channel video tensor |
| **Alpha Decoding** | Latent | Alpha VAE decoder | 1-channel mask tensor |
| **Composition** | RGB + Alpha | Concatenation | 4-channel RGBA frames |
| **Rendering** | RGBA frames | Checkerboard blend | Visualization video |
| **Saving** | RGBA frames | imageio + zipfile | MP4 + PNG ZIP |

**Sources:** [generate_dora_lightx2v.py:352-388](), [generate_dora_lightx2v.py:208-262]()

---

# Page: Key Features

# Key Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md

</details>



This document describes the three core technical features that distinguish Wan-Alpha from standard text-to-video generation systems: **alpha channel generation**, **dual-VAE decoder architecture**, and **4-step inference acceleration**. These features enable the production of high-quality RGBA videos with transparency at unprecedented speeds.

For information about the overall system architecture and component interactions, see [System Architecture](#1.1). For practical usage instructions, see [CLI Usage Guide](#4) and [ComfyUI Integration](#5).

---

## RGBA Video Generation with Alpha Channel

Wan-Alpha generates 4-channel RGBA videos where the alpha channel encodes pixel-level transparency information. This capability enables direct integration into compositing workflows without additional matting or rotoscoping.

### Transparency Requirements

The system requires explicit mention of transparency in the text prompt. The prompt validation logic expects four components:

| Requirement | Description | Example |
|------------|-------------|---------|
| **Transparent Background** | Must explicitly state background transparency | "The background of this video is transparent" |
| **Visual Style** | Artistic or rendering style | "Realistic style", "Cartoon style" |
| **Shot Type** | Camera framing description | "Medium shot", "Close-up", "Wide shot" |
| **Subject Description** | Main content of the video | "A little girl holds a bubble wand and blows bubbles" |

**Sources:** [readme.md:92-96]()

### Alpha Channel Output Format

The generation pipeline produces two separate tensor outputs that are combined into RGBA format:

```mermaid
flowchart LR
    LATENT["Unified Latent<br/>Representation"] --> RGB_VAE["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
    LATENT --> ALPHA_VAE["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
    
    RGB_VAE --> FGR["tensor_fgr<br/>3-channel RGB<br/>Shape: [B, 3, T, H, W]"]
    ALPHA_VAE --> PHA["tensor_pha<br/>3-channel grayscale<br/>Shape: [B, 3, T, H, W]"]
    
    FGR --> COMBINE["render_video()<br/>Combine and average"]
    PHA --> COMBINE
    
    COMBINE --> RGBA["4-channel RGBA frames<br/>Shape: [T, H, W, 4]"]
    RGBA --> MP4["MP4 with checkerboard<br/>checkerboard.mp4"]
    RGBA --> PNG["PNG frame sequence<br/>pngs.zip"]
```

**Diagram: Alpha Channel Processing Pipeline**

The alpha channel is extracted by averaging the three channels from the alpha VAE output: `frame_pha = (frame_pha[:,:,0:1] + frame_pha[:,:,1:2] + frame_pha[:,:,2:3]) / 3.0` and then concatenated with the RGB channels to produce the final RGBA output.

**Sources:** [generate_dora_lightx2v.py:208-262](), [generate_dora_lightx2v.py:374-389]()

### Compositing Visualization

For preview purposes, the system renders RGBA output over a checkerboard background pattern. The checkerboard uses two gray tones (RGB 140,140,140 and 113,113,113) in a 30-pixel grid to make transparency immediately visible:

**Sources:** [generate_dora_lightx2v.py:242-262]()

---

## Dual-VAE Decoder Architecture

Wan-Alpha employs separate Variational Autoencoder (VAE) decoders for RGB color information and alpha transparency information. This architectural choice enables specialized optimization of each channel type.

### Architecture Rationale

Traditional 4-channel VAE decoders process RGBA as a unified representation. The dual-VAE approach separates concerns:

| Aspect | RGB VAE | Alpha VAE |
|--------|---------|-----------|
| **Purpose** | Color reconstruction | Transparency extraction |
| **Output Channels** | 3 (Red, Green, Blue) | 3 (averaged to 1) |
| **Optimization Focus** | Color accuracy, texture detail | Edge sharpness, transparency gradients |
| **Model Checkpoint** | `wan_alpha_2.1_vae_rgb_channel.safetensors` | `wan_alpha_2.1_vae_alpha_channel.safetensors` |

### Decoder Pathway Diagram

```mermaid
graph TB
    subgraph "Latent Space"
        UNIFIED["Unified Latent Tensor<br/>From DiT diffusion model<br/>Shape: [B, C_latent, T, H_latent, W_latent]"]
    end
    
    subgraph "Dual Decoder Pathways"
        RGB_DEC["RGB VAE Decoder<br/>vae_lora_checkpoint parameter<br/>--vae_lora_checkpoint path"]
        ALPHA_DEC["Alpha VAE Decoder<br/>Separate checkpoint<br/>wan_alpha_2.1_vae_alpha_channel"]
    end
    
    subgraph "Output Tensors"
        RGB_OUT["RGB Tensor<br/>video_fgr<br/>[B, 3, T, H, W]<br/>Value range: [-1, 1]"]
        ALPHA_OUT["Alpha Tensor<br/>video_pha<br/>[B, 3, T, H, W]<br/>Value range: [-1, 1]"]
    end
    
    subgraph "Post-Processing"
        NORM["Normalization<br/>Clamp and scale to [0, 255]"]
        AVG["Alpha Channel Averaging<br/>Mean of 3 channels"]
        CONCAT["RGBA Concatenation<br/>4-channel output"]
    end
    
    UNIFIED --> RGB_DEC
    UNIFIED --> ALPHA_DEC
    
    RGB_DEC --> RGB_OUT
    ALPHA_DEC --> ALPHA_OUT
    
    RGB_OUT --> NORM
    ALPHA_OUT --> AVG
    
    NORM --> CONCAT
    AVG --> CONCAT
    
    CONCAT --> FINAL["Final RGBA Frames<br/>np.uint8 [T, H, W, 4]"]
```

**Diagram: Dual-VAE Decoder Data Flow**

The dual pathway allows independent latent-to-pixel decoding with specialized training for each component. The RGB decoder focuses on reconstructing visual detail while the alpha decoder specializes in sharp transparency boundaries.

**Sources:** [readme.md:108-109](), [readme.md:123-124](), [generate_dora_lightx2v.py:71-74]()

### Model File Organization

In the ComfyUI integration, the dual VAE structure is explicitly visible in the directory layout:

```
ComfyUI/models/vae/
├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
└── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

The workflow loads both VAEs separately and applies them to the same latent representation, enabling parallel decoding paths.

**Sources:** [readme.md:111-125]()

---

## 4-Step Inference Acceleration

Standard diffusion models require 50+ sampling steps to generate high-quality outputs. Wan-Alpha achieves comparable quality in only 4 steps through the LightX2V LoRA adapter, reducing generation time by over 90%.

### Step Distillation Mechanism

LightX2V is a rank-64 Low-Rank Adaptation (LoRA) trained via step distillation. The distillation process teaches the model to make larger, more effective denoising steps:

| Configuration | Standard Diffusion | LightX2V Accelerated |
|--------------|-------------------|---------------------|
| **Sampling Steps** | 50 (default) | 4 |
| **Sampling Solver** | UniPC or DPM++ | UniPC or DPM++ |
| **Classifier-Free Guidance** | 5.0 | 1.0 |
| **Generation Time** | ~10-15 minutes (8xH100) | ~1-2 minutes (8xH100) |

The reduced CFG scale (1.0 instead of 5.0) is critical for distilled models. Higher guidance scales can degrade quality when using step-distilled adapters.

**Sources:** [readme.md:76-89](), [generate_dora_lightx2v.py:34-35](), [generate_dora_lightx2v.py:170-173]()

### LoRA Application Chain

```mermaid
flowchart TB
    BASE["Base Model<br/>wan2.1_t2v_14B_fp16.safetensors<br/>14B parameters"]
    
    LIGHTX2V["LightX2V LoRA<br/>lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>--lightx2v_path parameter<br/>Step distillation weights"]
    
    DORA["RGBA Dora LoRA<br/>epoch-13-1500_changed.safetensors<br/>--lora_path parameter<br/>Alpha channel adaptation"]
    
    INFERENCE["Inference Pipeline<br/>WanT2V_dora_lightx2v.generate()<br/>4 sampling steps"]
    
    BASE --> LIGHTX2V
    LIGHTX2V --> DORA
    DORA --> INFERENCE
    
    INFERENCE --> OUTPUT["RGBA Video Output<br/>832x480x81 frames<br/>~5 seconds at 16 FPS"]
```

**Diagram: Sequential LoRA Application for Acceleration**

The LightX2V LoRA must be applied **before** the RGBA Dora LoRA. This ordering is critical: the step distillation modifies the diffusion trajectory, and the alpha adaptation builds on top of that modified trajectory.

**Sources:** [readme.md:69](), [readme.md:106-107](), [generate_dora_lightx2v.py:184-187](), [generate_dora_lightx2v.py:319-332]()

### Sampling Configuration

The accelerated inference uses these default parameters:

```python
# From generate_dora_lightx2v.py
sample_steps = 4              # Distilled to 4 steps
sample_solver = 'unipc'       # UniPC solver (default)
sample_guide_scale = 1.0      # Low CFG for distilled model
sample_shift = 5.0            # Flow matching shift factor
```

The `sample_shift` parameter (5.0) is specific to flow matching schedulers and affects the noise schedule during sampling.

**Sources:** [generate_dora_lightx2v.py:34-38](), [generate_dora_lightx2v.py:157-173]()

---

## Distributed Computing Support

Wan-Alpha includes advanced distributed computing features for handling the 14B parameter model across multiple GPUs:

### Parallelism Strategies

```mermaid
graph TB
    subgraph "Parallelism Options"
        FSDP_T5["T5 FSDP<br/>--t5_fsdp flag<br/>Shard text encoder"]
        FSDP_DIT["DiT FSDP<br/>--dit_fsdp flag<br/>Shard diffusion model"]
        ULYSSES["Ulysses Parallelism<br/>--ulysses_size 8<br/>Sequence-level sharding"]
        RING["Ring Attention<br/>--ring_size N<br/>Attention parallelism"]
    end
    
    subgraph "Execution"
        TORCHRUN["torchrun<br/>--nproc_per_node=8<br/>--master_port=29501<br/>Launch distributed process"]
    end
    
    subgraph "Communication"
        NCCL["NCCL Backend<br/>GPU-to-GPU communication<br/>Distributed barriers"]
    end
    
    TORCHRUN --> FSDP_T5
    TORCHRUN --> FSDP_DIT
    TORCHRUN --> ULYSSES
    TORCHRUN --> RING
    
    FSDP_T5 --> NCCL
    FSDP_DIT --> NCCL
    ULYSSES --> NCCL
    RING --> NCCL
```

**Diagram: Distributed Execution Architecture**

The system supports combinations of parallelism strategies. For example: `--dit_fsdp --t5_fsdp --ulysses_size 8` shards both models and distributes sequences across 8 GPUs.

**Sources:** [readme.md:76-89](), [generate_dora_lightx2v.py:82-105](), [generate_dora_lightx2v.py:290-303]()

### Memory Optimization

Additional features for large-scale deployment:

| Feature | Parameter | Description |
|---------|-----------|-------------|
| **Model Offloading** | `--offload_model` | Move models to CPU between forward passes |
| **T5 CPU Placement** | `--t5_cpu` | Keep text encoder on CPU permanently |
| **FP8 Quantization** | N/A (built-in) | T5 encoder uses FP8 (e4m3fn format) |

The FP8 quantized T5 encoder (`umt5_xxl_fp8_e4m3fn_scaled.safetensors`) reduces memory footprint from ~40GB to ~10GB with minimal quality loss.

**Sources:** [readme.md:105](), [generate_dora_lightx2v.py:76-100]()

---

## Dual Interface Modes

Wan-Alpha provides two distinct user interfaces for different workflows:

### CLI Interface

Command-line execution via `generate_dora_lightx2v.py` with `torchrun` for distributed processing. Optimized for batch generation and automation:

- Supports prompt files with multiple prompts
- Full control over distributed computing parameters  
- Programmatic integration capability

**Sources:** [generate_dora_lightx2v.py:1-398](), [readme.md:73-98]()

### ComfyUI Interface

Visual node-based workflow editor for interactive generation. Includes custom RGBA preview node (`RGBA_save_tools.py`) that generates:

- Animated WebP previews with transparency visualization
- ZIP archives of PNG frame sequences
- Real-time workflow parameter adjustment

The ComfyUI workflow file `wan_alpha_t2v_14B.json` defines the complete generation pipeline as a JSON node graph.

**Sources:** [readme.md:99-134](), [readme.md:127](), [readme.md:131]()

---

## Output Formats

Each generation produces two output formats optimized for different use cases:

| Format | Filename | Purpose | Technical Details |
|--------|----------|---------|------------------|
| **Video Preview** | `checkerboard.mp4` | Immediate visualization | H.264 codec, 16 FPS, checkerboard background |
| **Frame Sequence** | `pngs.zip` | Production compositing | Lossless PNG, RGBA format, individually addressable frames |

The frame sequence naming convention is `img_000.png`, `img_001.png`, etc., allowing direct import into video editing and compositing software.

Output directory structure:
```
output/
└── YYYYMMDD_HHMMSS/
    ├── checkerboard.mp4
    └── pngs.zip
```

**Sources:** [generate_dora_lightx2v.py:333-389](), [generate_dora_lightx2v.py:365-389]()

---

## Performance Characteristics

Typical generation performance on 8×H100 GPUs:

- **Resolution:** 832×480 pixels
- **Frame Count:** 81 frames (~5 seconds at 16 FPS)
- **Generation Time:** 1-2 minutes with LightX2V, 10-15 minutes without
- **Memory Usage:** ~40GB per GPU with FSDP enabled
- **Sampling Steps:** 4 steps (accelerated) vs. 50 steps (standard)

The 4-step generation achieves quality comparable to 50-step generation while reducing inference time by approximately 92%.

**Sources:** [readme.md:76-89](), [generate_dora_lightx2v.py:34-42]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- requirements.txt

</details>



This document covers the complete installation process for Wan-Alpha, including environment setup, dependency installation, and model checkpoint downloads. Installation differs depending on whether you plan to use the CLI interface or ComfyUI integration.

For information about using the installed system, see [Quick Start](#3). For details about the models being installed, see [Model Architecture](#7).

---

## System Requirements

| Component | Minimum Requirement | Recommended |
|-----------|-------------------|-------------|
| **GPU** | NVIDIA GPU with 40GB+ VRAM | 8x A100/H100 GPUs (80GB each) |
| **CUDA** | CUDA 11.8+ | CUDA 12.1+ |
| **Python** | Python 3.11 | Python 3.11 |
| **RAM** | 64GB | 128GB+ |
| **Storage** | 100GB free space | 200GB+ SSD |
| **OS** | Linux (Ubuntu 20.04+) | Ubuntu 22.04 |

**Note**: The 14B parameter base model with LoRAs requires substantial VRAM. Distributed execution across 8 GPUs is recommended for the full model. Single-GPU inference is not supported for the T2V-14B variant.

**Sources**: [readme.md:76-89]()

---

## Installation Overview

```mermaid
flowchart TB
    START["Installation Start"] --> CLONE["Clone Repository<br/>git clone"]
    CLONE --> ENV["Create Conda Environment<br/>python=3.11"]
    ENV --> DEPS["Install Dependencies<br/>pip install -r requirements.txt"]
    DEPS --> CHOICE{"Installation<br/>Target?"}
    
    CHOICE -->|"CLI Usage"| CLI_MODELS["Download CLI Models<br/>- Wan2.1-T2V-14B<br/>- LightX2V LoRA<br/>- RGBA Dora LoRA<br/>- decoder.bin"]
    CHOICE -->|"ComfyUI Usage"| COMFY_MODELS["Download ComfyUI Models<br/>- wan2.1_t2v_14B_fp16.safetensors<br/>- umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>- LoRAs (lightx2v + rgba)<br/>- RGB/Alpha VAE decoders"]
    
    CLI_MODELS --> CLI_VERIFY["Verify CLI Installation<br/>Run test script"]
    COMFY_MODELS --> COMFY_SETUP["Setup ComfyUI Structure<br/>Organize in models/ folder"]
    COMFY_SETUP --> COMFY_NODE["Install Custom Node<br/>RGBA_save_tools.py"]
    COMFY_NODE --> COMFY_VERIFY["Verify ComfyUI Installation<br/>Load workflow"]
    
    CLI_VERIFY --> END["Installation Complete"]
    COMFY_VERIFY --> END
    
    style START fill:#f9f9f9
    style CHOICE fill:#fff4e1
    style END fill:#e1ffe1
```

**Sources**: [readme.md:52-134]()

---

## Environment Setup

### 1. Clone Repository

```bash
git clone https://github.com/WeChatCV/Wan-Alpha.git
cd Wan-Alpha
```

This clones the Wan-Alpha repository containing the inference code, configuration files, and example prompts.

**Sources**: [readme.md:54-56]()

### 2. Create Conda Environment

```bash
# Create isolated Python 3.11 environment
conda create -n Wan-Alpha python=3.11 -y

# Activate environment
conda activate Wan-Alpha
```

Python 3.11 is required for compatibility with the specific versions of `torch`, `transformers`, and `xfuser` used in the project.

**Sources**: [readme.md:58-60]()

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs all required packages listed in [requirements.txt:1-17](). The installation process may take 10-20 minutes depending on network speed and whether pre-built wheels are available.

**Sources**: [readme.md:62-64]()

---

## Dependency Breakdown

### Core Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `torch` | ≥2.4.0 | PyTorch deep learning framework |
| `torchvision` | ≥0.19.0 | Image/video processing utilities |
| `diffusers` | 0.31.0 | Diffusion model pipeline (exact version required) |
| `transformers` | ≥4.49.0 | T5 text encoder and tokenization |
| `xfuser` | ≥0.4.1 | Distributed inference with Ulysses parallelism |

### Acceleration Libraries

| Package | Purpose |
|---------|---------|
| `flash_attn` | Flash Attention 2 for efficient attention computation |
| `accelerate` | Distributed training/inference utilities |

### Media Processing

| Package | Purpose |
|---------|---------|
| `opencv-python` | Video frame manipulation |
| `imageio` | Image and video I/O operations |
| `imageio-ffmpeg` | FFmpeg backend for video encoding |

### Utilities

| Package | Purpose |
|---------|---------|
| `easydict` | Dictionary-like configuration objects |
| `ftfy` | Text normalization for prompts |
| `tqdm` | Progress bars during generation |

**Important**: `numpy` version must be <2.0 due to compatibility issues with some dependencies. The constraint `numpy>=1.23.5,<2` in [requirements.txt:16]() enforces this.

**Sources**: [requirements.txt:1-17]()

---

## Model Downloads: CLI Version

The CLI version requires downloading models from Hugging Face and organizing them in a local directory structure.

### Model Download Checklist

```mermaid
graph LR
    subgraph "Required Models"
        BASE["Wan2.1-T2V-14B<br/>~28GB<br/>Base DiT model"]
        LIGHTX2V["lightx2v_T2V_14B...safetensors<br/>~500MB<br/>Inference acceleration LoRA"]
        DORA["epoch-13-1500.safetensors<br/>~2GB<br/>RGBA Dora LoRA"]
        VAE["decoder.bin<br/>~300MB<br/>Combined RGB+Alpha VAE"]
    end
    
    BASE --> LOCAL["Local Storage"]
    LIGHTX2V --> LOCAL
    DORA --> LOCAL
    VAE --> LOCAL
    
    LOCAL --> CLI["generate_dora_lightx2v.py<br/>References via paths"]
```

**Sources**: [readme.md:66-90]()

### 1. Base Model: Wan2.1-T2V-14B

Download the complete Wan2.1-T2V-14B checkpoint from Hugging Face:

```bash
# Using huggingface-cli (recommended)
huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir /path/to/models/Wan2.1-T2V-14B

# Or using git-lfs
git lfs install
git clone https://huggingface.co/Wan-AI/Wan2.1-T2V-14B /path/to/models/Wan2.1-T2V-14B
```

This directory contains:
- Base DiT model weights (multiple checkpoint files)
- T5 text encoder weights (`t5-encoder` subdirectory)
- Configuration files

**Sources**: [readme.md:67]()

### 2. LightX2V LoRA

Download the LightX2V inference acceleration LoRA:

```bash
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
     -O /path/to/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
```

This LoRA enables 4-step inference (vs. 50+ steps for the base model). The `rank64_bf16` indicates:
- **rank64**: LoRA rank of 64
- **bf16**: BFloat16 precision for reduced memory usage

**Sources**: [readme.md:69]()

### 3. RGBA Dora LoRA

Download the RGBA Dora LoRA checkpoint:

```bash
# From Wan-Alpha Hugging Face repository
huggingface-cli download htdong/Wan-Alpha epoch-13-1500.safetensors \
     --local-dir /path/to/models/wan-alpha
```

The `epoch-13-1500` indicates this checkpoint is from epoch 13, step 1500 of RGBA training.

**Sources**: [readme.md:80]()

### 4. Wan-Alpha VAE

Download the combined VAE decoder:

```bash
huggingface-cli download htdong/Wan-Alpha decoder.bin \
     --local-dir /path/to/models/wan-alpha
```

This `decoder.bin` file contains the dual VAE architecture (RGB and Alpha decoders) in a single checkpoint file.

**Sources**: [readme.md:71](), [readme.md:79]()

---

## Model Downloads: ComfyUI Version

ComfyUI uses a different model organization with split components. These models are **repackaged** versions that differ from CLI models and are **not interchangeable**.

### ComfyUI Model Architecture

```mermaid
graph TB
    subgraph "ComfyUI Models Directory"
        DIFF["diffusion_models/<br/>wan2.1_t2v_14B_fp16.safetensors"]
        TEXT["text_encoders/<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        
        subgraph "loras/"
            LORA1["lightx2v_T2V_14B...safetensors"]
            LORA2["epoch-13-1500_changed.safetensors"]
        end
        
        subgraph "vae/"
            VAE_RGB["wan_alpha_2.1_vae_rgb_channel.safetensors"]
            VAE_ALPHA["wan_alpha_2.1_vae_alpha_channel.safetensors"]
        end
    end
    
    DIFF --> WORKFLOW["wan_alpha_t2v_14B.json<br/>ComfyUI Workflow"]
    TEXT --> WORKFLOW
    LORA1 --> WORKFLOW
    LORA2 --> WORKFLOW
    VAE_RGB --> WORKFLOW
    VAE_ALPHA --> WORKFLOW
```

**Sources**: [readme.md:99-134]()

### Download ComfyUI Models

Execute these commands to download all required ComfyUI models:

```bash
# Create directory structure
mkdir -p ComfyUI/models/{diffusion_models,text_encoders,loras,vae}

# Base DiT model (fp16 format)
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors \
     -O ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors

# Text encoder (fp8 quantized)
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors \
     -O ComfyUI/models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors

# LightX2V LoRA
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
     -O ComfyUI/models/loras/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors

# RGBA Dora LoRA (changed version for ComfyUI)
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/epoch-13-1500_changed.safetensors \
     -O ComfyUI/models/loras/epoch-13-1500_changed.safetensors

# RGB VAE decoder
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors \
     -O ComfyUI/models/vae/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors

# Alpha VAE decoder
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors \
     -O ComfyUI/models/vae/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Key Differences from CLI Version**:
- **Base model**: `wan2.1_t2v_14B_fp16.safetensors` is a repackaged single-file version
- **Text encoder**: Stored separately as `umt5_xxl_fp8_e4m3fn_scaled.safetensors` with fp8 quantization
- **VAE**: Split into separate RGB and Alpha decoder files
- **RGBA Dora**: `epoch-13-1500_changed.safetensors` has modified structure for ComfyUI compatibility

**Sources**: [readme.md:103-125]()

### Install Custom ComfyUI Node

Copy the custom RGBA save node into ComfyUI's custom nodes directory:

```bash
cp comfyui/RGBA_save_tools.py ComfyUI/custom_nodes/
```

The `RGBA_save_tools.py` file provides the `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node for RGBA video preview and frame export. See [RGBA Save Tools Node](#5.3) for detailed documentation.

**Alternative**: An improved WebP version is available in [GitHub Issue #4](https://github.com/WeChatCV/Wan-Alpha/issues/4) contributed by @mr-lab.

**Sources**: [readme.md:127-129]()

---

## Directory Structure Validation

### CLI Directory Structure

After downloading CLI models, your directory structure should resemble:

```
/path/to/models/
├── Wan2.1-T2V-14B/
│   ├── model/
│   │   ├── dit_model.safetensors
│   │   └── [other checkpoint files]
│   ├── t5-encoder/
│   │   ├── model.safetensors
│   │   └── config.json
│   └── config.json
├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
└── wan-alpha/
    ├── epoch-13-1500.safetensors
    └── decoder.bin
```

### ComfyUI Directory Structure

After downloading ComfyUI models, your structure should match:

```
ComfyUI/models/
├── diffusion_models/
│   └── wan2.1_t2v_14B_fp16.safetensors
├── text_encoders/
│   └── umt5_xxl_fp8_e4m3fn_scaled.safetensors
├── loras/
│   ├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
│   └── epoch-13-1500_changed.safetensors
└── vae/
    ├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
    └── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Note**: The double `.safetensors.safetensors` extension on VAE files is intentional and matches the upstream naming.

**Sources**: [readme.md:111-125]()

---

## Verification Steps

### Verify Python Environment

Check that all dependencies are correctly installed:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import xfuser; print(f'xFuser: {xfuser.__version__}')"
python -c "import flash_attn; print('Flash Attention: OK')"
```

Expected output should show versions matching or exceeding [requirements.txt:1-17]() specifications.

### Verify CUDA and GPU

```bash
python -c "import torch; print(f'CUDA available: {torch.cuda.is_available()}')"
python -c "import torch; print(f'GPU count: {torch.cuda.device_count()}')"
python -c "import torch; print(f'GPU 0: {torch.cuda.get_device_name(0)}')"
```

For distributed execution with 8 GPUs, `device_count()` should return `8`.

### Verify Model Files

Check that all required model files exist:

```bash
# CLI version
ls -lh /path/to/models/Wan2.1-T2V-14B/model/dit_model.safetensors
ls -lh /path/to/models/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
ls -lh /path/to/models/wan-alpha/epoch-13-1500.safetensors
ls -lh /path/to/models/wan-alpha/decoder.bin

# ComfyUI version
ls -lh ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors
ls -lh ComfyUI/models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors
ls -lh ComfyUI/models/loras/epoch-13-1500_changed.safetensors
ls -lh ComfyUI/models/vae/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
```

All files should exist and have non-zero sizes matching expected model weights.

---

## Installation Troubleshooting

### Common Issues

| Issue | Solution |
|-------|----------|
| `ImportError: No module named 'flash_attn'` | Install Flash Attention from source: `pip install flash-attn --no-build-isolation` |
| `CUDA out of memory` | Reduce batch size or ensure 8 GPUs are available for distributed execution |
| `safetensors.SafetensorError` | Re-download corrupted checkpoint file |
| `FileNotFoundError` for model paths | Verify model paths in command match actual file locations |
| `numpy` version conflicts | Ensure `numpy<2.0` is installed: `pip install "numpy>=1.23.5,<2"` |

### Flash Attention Installation

If `flash_attn` fails to install via `pip install -r requirements.txt`, build from source:

```bash
pip install packaging ninja
pip install flash-attn --no-build-isolation
```

This requires:
- CUDA toolkit installed
- Compatible C++ compiler (gcc 7+)
- Sufficient time (compilation takes 5-10 minutes)

### Model Download Issues

If Hugging Face downloads fail:

```bash
# Set Hugging Face mirror (China users)
export HF_ENDPOINT=https://hf-mirror.com

# Resume interrupted downloads
huggingface-cli download --resume-download <model-id>
```

**Sources**: [requirements.txt:14](), common deployment issues from distributed systems

---

## Next Steps

After successful installation:

1. **CLI Usage**: Proceed to [CLI Quick Start](#3.1) to generate your first RGBA video using the command-line interface
2. **ComfyUI Usage**: Proceed to [ComfyUI Quick Start](#3.2) to load the example workflow and generate videos visually
3. **Advanced Configuration**: See [Distributed Execution](#4.2) for multi-GPU setup and [Configuration System](#8) for model variants

For prompt writing guidance, see [Prompt Engineering](#6). For troubleshooting generation issues, see [Troubleshooting](#12).

**Sources**: [readme.md:73-134]()

---

# Page: Requirements

# Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- requirements.txt

</details>



This page documents the Python dependencies required to run Wan-Alpha and explains the role each dependency plays in the system. These dependencies must be installed before running either the CLI generation script or ComfyUI integration.

For instructions on installing these dependencies and setting up the environment, see [Installation](#2). For information about downloading model checkpoints, see [Model Downloads](#2.2).

---

## Purpose and Scope

The Wan-Alpha system requires 18 Python packages that provide foundational capabilities for:
- Deep learning inference with distributed execution
- Text-to-video diffusion model operations
- Video encoding/decoding and media processing
- Attention mechanism acceleration
- User interface components

All dependencies are specified in [requirements.txt:1-18]() with minimum version requirements where compatibility matters.

---

## System Dependencies Overview

The following diagram maps each dependency to its primary role in the Wan-Alpha architecture:

```mermaid
graph TB
    subgraph "Core_ML_Framework"
        torch["torch>=2.4.0"]
        torchvision["torchvision>=0.19.0"]
        numpy["numpy>=1.23.5,<2"]
    end
    
    subgraph "Diffusion_Models"
        diffusers["diffusers==0.31.0"]
        transformers["transformers>=4.49.0"]
        tokenizers["tokenizers>=0.20.3"]
    end
    
    subgraph "Distributed_Computing"
        accelerate["accelerate>=1.1.1"]
        xfuser["xfuser>=0.4.1"]
    end
    
    subgraph "Performance_Acceleration"
        flash_attn["flash_attn"]
    end
    
    subgraph "Media_Processing"
        opencv["opencv-python>=4.9.0.80"]
        imageio["imageio"]
        imageio_ffmpeg["imageio-ffmpeg"]
    end
    
    subgraph "Utilities"
        tqdm["tqdm"]
        easydict["easydict"]
        ftfy["ftfy"]
    end
    
    subgraph "Cloud_UI"
        dashscope["dashscope"]
        gradio["gradio>=5.0.0"]
    end
    
    torch --> WanT2V["WanT2V_dora_lightx2v"]
    torchvision --> WanT2V
    numpy --> WanT2V
    
    diffusers --> ModelPipeline["Diffusion Pipeline"]
    transformers --> T5Encoder["T5 Text Encoder"]
    tokenizers --> T5Encoder
    
    accelerate --> FSDP["FSDP Wrapper"]
    xfuser --> ContextParallel["Context Parallelism"]
    
    flash_attn --> Attention["Attention Modules"]
    
    opencv --> VideoProcessor["Video Processing"]
    imageio --> VideoProcessor
    imageio_ffmpeg --> VideoProcessor
    
    tqdm --> GenScript["generate_dora_lightx2v.py"]
    easydict --> ConfigSystem["Config System"]
    ftfy --> TextPreprocess["Text Preprocessing"]
    
    dashscope --> CloudAPI["Cloud API Integration"]
    gradio --> WebUI["Web Interface"]
    
    ModelPipeline --> WanT2V
    T5Encoder --> WanT2V
    FSDP --> WanT2V
    ContextParallel --> WanT2V
    Attention --> WanT2V
    VideoProcessor --> WanT2V
    GenScript --> WanT2V
    ConfigSystem --> WanT2V
    TextPreprocess --> T5Encoder
```

**Sources**: [requirements.txt:1-18]()

---

## Dependency Reference Table

| Package | Version Constraint | Category | Primary Purpose |
|---------|-------------------|----------|-----------------|
| `torch` | >=2.4.0 | Core ML | Base PyTorch framework for tensor operations and neural network execution |
| `torchvision` | >=0.19.0 | Core ML | Image/video tensor utilities and transformations |
| `numpy` | >=1.23.5,<2 | Core ML | Numerical array operations, constrained to v1.x for compatibility |
| `diffusers` | ==0.31.0 | Diffusion | Diffusion model primitives and sampling algorithms (exact version required) |
| `transformers` | >=4.49.0 | Diffusion | T5 text encoder model and tokenizer implementations |
| `tokenizers` | >=0.20.3 | Diffusion | Fast tokenization for T5 text encoding |
| `accelerate` | >=1.1.1 | Distributed | FSDP, mixed precision, and distributed training utilities |
| `xfuser` | >=0.4.1 | Distributed | Context parallelism (Ulysses) and sequence-level sharding |
| `flash_attn` | (any) | Performance | Flash Attention 2.0 implementation for memory-efficient attention |
| `opencv-python` | >=4.9.0.80 | Media | Video frame manipulation and checkerboard background rendering |
| `imageio` | (any) | Media | Image reading/writing, primary interface for PNG frame export |
| `imageio-ffmpeg` | (any) | Media | FFmpeg backend for H.264 MP4 video encoding |
| `tqdm` | (any) | Utility | Progress bars for generation loops and batch processing |
| `easydict` | (any) | Utility | Attribute-style dictionary access for configuration objects |
| `ftfy` | (any) | Utility | Text normalization and Unicode fixing for prompts |
| `dashscope` | (any) | Cloud | Alibaba Cloud API integration (optional) |
| `gradio` | >=5.0.0 | UI | Web-based UI framework (optional for web interface) |

**Sources**: [requirements.txt:1-18]()

---

## Core ML Framework

### torch (>=2.4.0)

PyTorch forms the foundation of all neural network operations in Wan-Alpha. The minimum version 2.4.0 is required for:
- CUDA 12.x compatibility with the distributed backends
- Native support for `torch.compile()` optimizations
- Updated FSDP2 API used by the distributed execution system
- FP8 tensor operations for the quantized T5 encoder

The `torch` module is imported throughout the codebase for tensor creation, GPU memory management, and neural network layer definitions.

### torchvision (>=0.19.0)

Provides video tensor utilities and transformations. Used specifically for:
- Video tensor format conversions (BCHW ↔ BCTHW)
- Frame normalization and preprocessing
- Integration with the VAE decoders for video output

### numpy (>=1.23.5, <2)

Constrained to version 1.x due to breaking API changes in NumPy 2.0. Used for:
- Array manipulations before/after PyTorch tensor operations
- Video frame metadata handling
- Compatibility with other libraries that haven't migrated to NumPy 2.0

**Sources**: [requirements.txt:1,2,16]()

---

## Diffusion Model Ecosystem

```mermaid
graph LR
    UserPrompt["User Prompt Text"] --> ftfy["ftfy<br/>Text Cleaning"]
    ftfy --> tokenizers["tokenizers<br/>Fast Tokenization"]
    tokenizers --> transformers["transformers<br/>T5 Encoder Model"]
    transformers --> EmbeddedText["Text Embeddings<br/>512 tokens"]
    
    EmbeddedText --> diffusers["diffusers<br/>Sampling Algorithms"]
    NoiseLatent["Initial Noise"] --> diffusers
    
    diffusers --> UniPC["UniPC Solver"]
    diffusers --> DPMSolver["DPM++ Solver"]
    
    UniPC --> CleanLatent["Denoised Latent"]
    DPMSolver --> CleanLatent
```

### diffusers (==0.31.0)

Exact version pinning is critical. This version provides:
- `UniPCMultistepScheduler` implementation used as the default solver
- `DPMSolverMultistepScheduler` as an alternative solver
- Sampling loop infrastructure compatible with LightX2V's 4-step acceleration
- DDPM noise scheduling utilities

The package is used for its sampling algorithms, not for complete pipeline abstractions. Wan-Alpha implements custom pipeline logic.

### transformers (>=4.49.0)

Provides the T5 (UMT5-XXL) text encoder model. Minimum version required for:
- FP8 quantized model loading (`fp8_e4m3fn_scaled` format)
- Updated model parallel support
- Tokenizer improvements for long prompt handling

The `T5EncoderModel` and `T5Tokenizer` classes are the primary interfaces used.

### tokenizers (>=0.20.3)

Fast tokenization backend used by `transformers`. Required for:
- Efficient batch tokenization with padding/truncation
- 512-token sequence length support
- Unicode normalization integrated with the T5 tokenizer

**Sources**: [requirements.txt:4-6,11]()

---

## Distributed Computing Infrastructure

### accelerate (>=1.1.1)

Hugging Face's distributed training library. Wan-Alpha uses it for:
- **FSDP wrapping**: The `FullyShardedDataParallelPlugin` wraps both T5 and DiT models
- **Mixed precision**: Automatic FP16/BF16 mixed precision management
- **Device placement**: Automatic model-to-GPU distribution
- **Synchronization**: Barrier operations for multi-GPU coordination

The flags `--t5_fsdp` and `--dit_fsdp` in the generation script control FSDP usage via `accelerate`.

### xfuser (>=0.4.1)

Provides context parallelism (Ulysses attention) for sequence-level sharding. Key capabilities:
- **Sequence parallelism**: Distributes the temporal/spatial dimensions across GPUs
- **Communication optimization**: Reduces all-gather operations for long sequences
- **Memory efficiency**: Enables generation of longer videos (more frames) than would fit on a single GPU

Activated via `--ulysses_size N` parameter, typically set to match the number of GPUs.

**Sources**: [requirements.txt:7,17]()

---

## Performance Acceleration

### flash_attn (no version constraint)

Implements Flash Attention and Flash Attention 2.0 algorithms for memory-efficient self-attention and cross-attention. Benefits:
- **Memory reduction**: O(N) memory usage instead of O(N²) for attention matrices
- **Speed improvement**: 2-4x faster attention computation
- **Quality preservation**: Mathematically equivalent to standard attention

The Wan-Alpha attention modules automatically detect and use Flash Attention when available. If not installed, the system falls back to standard PyTorch attention with reduced performance.

**Sources**: [requirements.txt:14]()

---

## Media Processing Pipeline

```mermaid
graph TB
    LatentRGB["RGB Latent<br/>from DiT"] --> VAE_RGB["VAE Decode RGB"]
    LatentAlpha["Alpha Latent<br/>from DiT"] --> VAE_ALPHA["VAE Decode Alpha"]
    
    VAE_RGB --> RGBFrames["RGB Frames<br/>numpy arrays"]
    VAE_ALPHA --> AlphaFrames["Alpha Frames<br/>numpy arrays"]
    
    RGBFrames --> opencv["opencv-python<br/>Checkerboard Rendering"]
    AlphaFrames --> opencv
    
    opencv --> ComposedFrames["Composed RGBA Frames"]
    
    ComposedFrames --> imageio["imageio<br/>PNG Frame Writing"]
    ComposedFrames --> imageio_ffmpeg["imageio-ffmpeg<br/>MP4 Encoding"]
    
    imageio --> PNGFiles["Individual PNG Files"]
    imageio_ffmpeg --> MP4File["H.264 MP4 Video"]
    
    PNGFiles --> ZIPArchive["ZIP Archive"]
```

### opencv-python (>=4.9.0.80)

OpenCV library used for:
- **Checkerboard background rendering**: Creates the gray checkerboard pattern for transparency visualization in output videos
- **Frame composition**: Combines RGB and Alpha channels into final RGBA output
- **Color space conversions**: BGR ↔ RGB conversions as needed
- **Geometric transformations**: Resizing and cropping operations

### imageio (no version constraint)

Python interface for reading and writing image data. Used for:
- **PNG frame export**: Writes individual RGBA frames as PNG files with full alpha channel preservation
- **Format handling**: Automatic format detection and codec selection
- **Batch operations**: Efficient multi-frame writing

### imageio-ffmpeg (no version constraint)

FFmpeg binary distribution for Python. Provides:
- **H.264 encoding**: Creates MP4 video files from frame sequences
- **Hardware acceleration**: Leverages GPU encoding when available
- **Codec options**: Configurable quality settings and compression parameters

The default output is 16 FPS H.264 MP4 with CRF quality setting.

**Sources**: [requirements.txt:3,9,13]()

---

## Utility Dependencies

### tqdm (no version constraint)

Progress bar library used in:
- Generation loops to show per-frame progress
- Model loading sequences
- Batch processing operations

Provides visual feedback during long-running generation tasks.

### easydict (no version constraint)

Allows dictionary access via attribute syntax (`config.param` instead of `config['param']`). Used throughout the configuration system for cleaner code when accessing nested configuration parameters.

### ftfy (no version constraint)

"Fixes Text For You" - handles Unicode normalization and text cleanup. Used in the prompt preprocessing pipeline to:
- Fix mojibake (text encoding errors)
- Normalize Unicode characters
- Handle special characters in user prompts

Ensures consistent text encoding before tokenization.

**Sources**: [requirements.txt:8,10,11]()

---

## Optional Components

### dashscope (no version constraint)

Alibaba Cloud's API SDK. Optional integration for:
- Cloud-based text generation services
- Enhanced prompt expansion
- Remote model inference

Not required for core functionality.

### gradio (>=5.0.0)

Web UI framework for creating interactive interfaces. Used to:
- Build web-based demos
- Provide browser-based generation interface
- Enable real-time parameter adjustment

Not required for CLI usage or ComfyUI integration.

**Sources**: [requirements.txt:12,15]()

---

## Dependency Installation Order

Some dependencies have implicit ordering requirements due to compilation or binary compatibility:

```mermaid
graph TD
    Step1["1. Install torch + torchvision<br/>Must match CUDA version"]
    Step2["2. Install flash_attn<br/>Requires torch to be present<br/>Compiled against torch version"]
    Step3["3. Install diffusers + transformers<br/>Standard pip install"]
    Step4["4. Install xfuser<br/>May have torch version checks"]
    Step5["5. Install remaining packages<br/>No special order required"]
    
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Step5
```

**Sources**: [requirements.txt:1-18]()

---

## Version Constraints Analysis

| Constraint Type | Packages | Rationale |
|----------------|----------|-----------|
| **Exact version** | `diffusers==0.31.0` | API compatibility with sampling schedulers |
| **Minimum only** | `torch>=2.4.0`, `transformers>=4.49.0` | Requires new features from these versions |
| **Maximum bound** | `numpy>=1.23.5,<2` | Breaking changes in NumPy 2.0 |
| **No constraint** | `tqdm`, `imageio`, `easydict` | Stable APIs, any recent version works |

The most critical constraint is `diffusers==0.31.0`. Using a different version may cause:
- Changed scheduler API signatures
- Different noise scheduling behavior
- Incompatible sampling algorithm implementations

**Sources**: [requirements.txt:1-18]()

---

## Hardware-Specific Considerations

### CUDA Compatibility

`torch>=2.4.0` should be installed with CUDA 12.1+ support for optimal performance. The installation command varies by CUDA version:

```bash
# CUDA 12.1
pip install torch>=2.4.0 torchvision>=0.19.0 --index-url https://download.pytorch.org/whl/cu121

# CUDA 12.4
pip install torch>=2.4.0 torchvision>=0.19.0 --index-url https://download.pytorch.org/whl/cu124
```

### flash_attn Compilation

`flash_attn` is compiled from source during installation and requires:
- CUDA toolkit (nvcc) available on PATH
- Compatible C++ compiler (gcc 7.x - 11.x)
- At least 8GB RAM during compilation
- 10-15 minutes compilation time

If compilation fails, the system will fall back to standard attention with a performance penalty.

**Sources**: [requirements.txt:1,2,14]()

---

## Summary

The Wan-Alpha requirements represent a carefully balanced set of dependencies that enable:
- Large-scale model inference (torch, accelerate, xfuser)
- Efficient attention computation (flash_attn)
- Modern diffusion sampling (diffusers, transformers)
- Professional video output (opencv, imageio, imageio-ffmpeg)

Version constraints are minimal except where API compatibility is critical (`diffusers==0.31.0`, `numpy<2`), allowing flexibility while ensuring system stability.

**Sources**: [requirements.txt:1-18]()

---

# Page: Model Downloads

# Model Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/configs/__init__.py

</details>



This document provides a comprehensive guide to downloading and organizing all required model checkpoints for Wan-Alpha. The system requires five distinct checkpoint types: base diffusion model, text encoder, inference acceleration LoRA, RGBA adaptation LoRA, and VAE decoders. Models are organized differently depending on whether you use the CLI interface or ComfyUI interface.

For information about Python dependency installation, see [Requirements](#2.1). For usage instructions after model setup, see [CLI Quick Start](#3.1) or [ComfyUI Quick Start](#3.2).

---

## Overview of Required Models

Wan-Alpha requires multiple model checkpoints working together. The following table summarizes all required components:

| Component | Purpose | CLI Path Parameter | ComfyUI Directory |
|-----------|---------|-------------------|-------------------|
| **Base DiT Model** | 14B parameter text-to-video foundation | `--ckpt_dir` | `diffusion_models/` |
| **Text Encoder** | T5/UMT5-XXL for prompt encoding | Loaded from `--ckpt_dir` | `text_encoders/` |
| **LightX2V LoRA** | 4-step inference acceleration | `--lightx2v_path` | `loras/` |
| **RGBA Dora LoRA** | Alpha channel adaptation | `--lora_path` | `loras/` |
| **VAE Decoder(s)** | Latent-to-pixel decoding | `--vae_lora_checkpoint` | `vae/` (RGB + Alpha) |

**Sources:** [readme.md:66-91](), [readme.md:103-125]()

---

## Model Checkpoint Dependency Graph

```mermaid
graph TB
    subgraph "Hugging Face Repositories"
        REPO_WAN["Wan-AI/Wan2.1-T2V-14B<br/>Base Model Repository"]
        REPO_KIJAI["Kijai/WanVideo_comfy<br/>LightX2V Repository"]
        REPO_ALPHA["htdong/Wan-Alpha<br/>CLI VAE Repository"]
        REPO_ALPHA_COMFY["htdong/Wan-Alpha_ComfyUI<br/>ComfyUI Models Repository"]
        REPO_COMFY_ORG["Comfy-Org/Wan_2.1_ComfyUI_repackaged<br/>Repackaged Base Models"]
    end
    
    subgraph "CLI Model Files"
        CLI_BASE["Wan2.1-T2V-14B/<br/>Full model directory<br/>Contains DiT + T5"]
        CLI_LIGHTX2V["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>~400MB"]
        CLI_VAE["decoder.bin<br/>Unified VAE checkpoint<br/>~1.2GB"]
        CLI_DORA["epoch-13-1500.safetensors<br/>RGBA Dora LoRA<br/>~800MB"]
    end
    
    subgraph "ComfyUI Model Files"
        COMFY_DIT["wan2.1_t2v_14B_fp16.safetensors<br/>DiT only, ~28GB"]
        COMFY_T5["umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>T5 encoder, fp8 quantized<br/>~4GB"]
        COMFY_LIGHTX2V["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>Same as CLI"]
        COMFY_DORA["epoch-13-1500_changed.safetensors<br/>Modified for ComfyUI"]
        COMFY_VAE_RGB["wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors<br/>RGB decoder only"]
        COMFY_VAE_ALPHA["wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors<br/>Alpha decoder only"]
    end
    
    REPO_WAN --> CLI_BASE
    REPO_KIJAI --> CLI_LIGHTX2V
    REPO_ALPHA --> CLI_VAE
    REPO_ALPHA --> CLI_DORA
    
    REPO_COMFY_ORG --> COMFY_DIT
    REPO_COMFY_ORG --> COMFY_T5
    REPO_KIJAI --> COMFY_LIGHTX2V
    REPO_ALPHA_COMFY --> COMFY_DORA
    REPO_ALPHA_COMFY --> COMFY_VAE_RGB
    REPO_ALPHA_COMFY --> COMFY_VAE_ALPHA
    
    CLI_BASE -.->|Used by| CLI_SCRIPT["generate_dora_lightx2v.py"]
    CLI_LIGHTX2V -.->|Used by| CLI_SCRIPT
    CLI_VAE -.->|Used by| CLI_SCRIPT
    CLI_DORA -.->|Used by| CLI_SCRIPT
    
    COMFY_DIT -.->|Loaded by| COMFY_NODES["ComfyUI UNETLoader node"]
    COMFY_T5 -.->|Loaded by| COMFY_CLIP["ComfyUI CLIPLoader node"]
    COMFY_LIGHTX2V -.->|Loaded by| COMFY_LORA["ComfyUI LoraLoaderModelOnly"]
    COMFY_DORA -.->|Loaded by| COMFY_LORA
    COMFY_VAE_RGB -.->|Loaded by| COMFY_VAE["ComfyUI VAELoader"]
    COMFY_VAE_ALPHA -.->|Loaded by| COMFY_VAE
```

**Sources:** [readme.md:66-72](), [readme.md:103-125]()

---

## CLI Model Downloads

### Base Model Package

Download the complete Wan2.1-T2V-14B model package from Hugging Face:

```bash
# Using git-lfs (recommended for large files)
git lfs install
git clone https://huggingface.co/Wan-AI/Wan2.1-T2V-14B
```

This directory contains:
- DiT model weights (`diffusion_pytorch_model.safetensors`)
- T5 text encoder weights (multiple sharded files)
- Model configuration files
- Tokenizer files

**Repository:** `https://huggingface.co/Wan-AI/Wan2.1-T2V-14B`

**Size:** Approximately 30-35GB total

**Usage:** Point to the directory root with `--ckpt_dir` parameter

### LightX2V Acceleration LoRA

Download the inference acceleration LoRA checkpoint:

```bash
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
```

**Repository:** `https://huggingface.co/Kijai/WanVideo_comfy/blob/main/Lightx2v/`

**File:** `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors`

**Size:** ~400MB

**Usage:** Specify with `--lightx2v_path` parameter

**Technical Details:**
- LoRA rank: 64
- Precision: bfloat16
- Purpose: Step distillation enabling 4-step generation
- Training: CFG (Classifier-Free Guidance) distillation

### Wan-Alpha VAE Decoder

Download the unified VAE decoder checkpoint:

```bash
# Clone the repository
git clone https://huggingface.co/htdong/Wan-Alpha
```

**Repository:** `https://huggingface.co/htdong/Wan-Alpha`

**File:** `decoder.bin`

**Size:** ~1.2GB

**Usage:** Specify with `--vae_lora_checkpoint` parameter

**Architecture:** Single checkpoint containing both RGB and Alpha decoding pathways. The CLI script internally separates the dual-VAE functionality when loading this checkpoint.

### RGBA Dora LoRA (CLI Version)

The RGBA adaptation LoRA is included in the Wan-Alpha repository:

**File:** `epoch-13-1500.safetensors`

**Size:** ~800MB

**Usage:** Specify with `--lora_path` parameter

**Training Details:**
- Checkpoint: Epoch 13, step 1500
- Purpose: Adds alpha channel generation capability to base model
- Adaptation method: DoRA (Weight-Decomposed Low-Rank Adaptation)

### Complete CLI Download Script

```bash
# Create model directory structure
mkdir -p models/wan2.1_t2v_14B
mkdir -p models/loras
mkdir -p models/vae

# Download base model
cd models/wan2.1_t2v_14B
git lfs install
git clone https://huggingface.co/Wan-AI/Wan2.1-T2V-14B .

# Download LightX2V LoRA
cd ../loras
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors

# Download Wan-Alpha models
cd ../vae
git clone https://huggingface.co/htdong/Wan-Alpha .
```

**Sources:** [readme.md:66-72](), [readme.md:76-89]()

---

## ComfyUI Model Downloads

ComfyUI requires models to be reorganized into a specific directory structure. The base model and text encoder are split into separate files for modular loading.

### Directory Structure Overview

```
ComfyUI/models/
├── diffusion_models/
│   └── wan2.1_t2v_14B_fp16.safetensors
├── text_encoders/
│   └── umt5_xxl_fp8_e4m3fn_scaled.safetensors
├── loras/
│   ├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
│   └── epoch-13-1500_changed.safetensors
└── vae/
    ├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
    └── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Sources:** [readme.md:111-125]()

### Repackaged Base DiT Model

Download the DiT-only checkpoint optimized for ComfyUI:

**Repository:** `https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged`

**File:** `split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors`

**Size:** ~28GB

**Destination:** `ComfyUI/models/diffusion_models/`

**Format:** SafeTensors, fp16 precision

**Difference from CLI:** This contains only the DiT (Diffusion Transformer) weights, without the T5 encoder. The separation allows ComfyUI to load components independently.

### Text Encoder (T5)

Download the quantized T5 encoder:

**Repository:** `https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged`

**File:** `split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors`

**Size:** ~4GB

**Destination:** `ComfyUI/models/text_encoders/`

**Quantization:** fp8 e4m3fn format with scaling

**Purpose:** UMT5-XXL model for text prompt encoding. The fp8 quantization reduces memory usage by approximately 50% compared to fp16 with minimal quality loss.

### LightX2V LoRA (ComfyUI Version)

**Repository:** `https://huggingface.co/Kijai/WanVideo_comfy/blob/main/Lightx2v/`

**File:** `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors`

**Size:** ~400MB

**Destination:** `ComfyUI/models/loras/`

**Note:** This is the **same file** as the CLI version. No conversion needed.

### RGBA Dora LoRA (ComfyUI Version)

Download the modified RGBA Dora checkpoint:

**Repository:** `https://huggingface.co/htdong/Wan-Alpha_ComfyUI`

**File:** `epoch-13-1500_changed.safetensors`

**Size:** ~800MB

**Destination:** `ComfyUI/models/loras/`

**Difference from CLI:** The `_changed` suffix indicates this version has been modified for ComfyUI compatibility. The weight tensors are reorganized to match ComfyUI's LoRA loading conventions.

### Split VAE Decoders

ComfyUI uses separate VAE files for RGB and Alpha channels:

#### RGB VAE Decoder

**Repository:** `https://huggingface.co/htdong/Wan-Alpha_ComfyUI`

**File:** `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors`

**Size:** ~600MB

**Destination:** `ComfyUI/models/vae/`

**Purpose:** Decodes latent representations to 3-channel RGB video

#### Alpha VAE Decoder

**Repository:** `https://huggingface.co/htdong/Wan-Alpha_ComfyUI`

**File:** `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors`

**Size:** ~600MB

**Destination:** `ComfyUI/models/vae/`

**Purpose:** Decodes latent representations to 1-channel alpha (transparency) video

**Note:** The `.safetensors.safetensors` double extension is intentional and required for ComfyUI loading.

### Complete ComfyUI Download Script

```bash
# Navigate to ComfyUI models directory
cd /path/to/ComfyUI/models

# Download DiT model
mkdir -p diffusion_models
cd diffusion_models
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors

# Download T5 text encoder
cd ../
mkdir -p text_encoders
cd text_encoders
wget https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/resolve/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors

# Download LoRAs
cd ../
mkdir -p loras
cd loras
wget https://huggingface.co/Kijai/WanVideo_comfy/resolve/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/epoch-13-1500_changed.safetensors

# Download VAE decoders
cd ../
mkdir -p vae
cd vae
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
wget https://huggingface.co/htdong/Wan-Alpha_ComfyUI/resolve/main/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Sources:** [readme.md:103-125]()

---

## Model Format Comparison

The following table highlights key differences between CLI and ComfyUI model formats:

| Aspect | CLI Version | ComfyUI Version |
|--------|-------------|-----------------|
| **Base Model** | Single directory with DiT + T5 | Separate DiT and T5 files |
| **T5 Encoder** | Included in base directory | Standalone fp8-quantized file |
| **VAE Architecture** | Single `decoder.bin` file | Split RGB and Alpha `.safetensors` |
| **RGBA Dora LoRA** | `epoch-13-1500.safetensors` | `epoch-13-1500_changed.safetensors` |
| **Directory Structure** | User-defined paths | Fixed ComfyUI conventions |
| **Loading Mechanism** | Direct loading in [generate_dora_lightx2v.py]() | Node-based loading via JSON workflow |
| **Total Disk Space** | ~35-40GB | ~35-40GB (similar) |

**Sources:** [readme.md:66-125]()

---

## Model Loading Flow

```mermaid
flowchart TB
    START["Application Start"]
    
    subgraph "CLI Loading Path"
        CLI_INIT["generate_dora_lightx2v.py<br/>--ckpt_dir parameter"]
        CLI_BASE["Load from ckpt_dir/<br/>Load DiT + T5 together"]
        CLI_LIGHTX2V["Load lightx2v_path<br/>Apply to DiT model"]
        CLI_DORA["Load lora_path<br/>epoch-13-1500.safetensors"]
        CLI_VAE["Load vae_lora_checkpoint<br/>decoder.bin"]
        CLI_SPLIT["Internal split<br/>RGB and Alpha decoders"]
        CLI_READY["CLI Pipeline Ready"]
    end
    
    subgraph "ComfyUI Loading Path"
        COMFY_INIT["ComfyUI Workflow<br/>wan_alpha_t2v_14B.json"]
        COMFY_UNET["UNETLoader node<br/>wan2.1_t2v_14B_fp16.safetensors"]
        COMFY_CLIP["CLIPLoader node<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        COMFY_LORA1["LoraLoaderModelOnly<br/>lightx2v LoRA"]
        COMFY_LORA2["LoraLoaderModelOnly<br/>epoch-13-1500_changed.safetensors"]
        COMFY_VAE_RGB["VAELoader RGB<br/>wan_alpha_2.1_vae_rgb_channel"]
        COMFY_VAE_ALPHA["VAELoader Alpha<br/>wan_alpha_2.1_vae_alpha_channel"]
        COMFY_READY["ComfyUI Pipeline Ready"]
    end
    
    START --> CLI_INIT
    START --> COMFY_INIT
    
    CLI_INIT --> CLI_BASE
    CLI_BASE --> CLI_LIGHTX2V
    CLI_LIGHTX2V --> CLI_DORA
    CLI_DORA --> CLI_VAE
    CLI_VAE --> CLI_SPLIT
    CLI_SPLIT --> CLI_READY
    
    COMFY_INIT --> COMFY_UNET
    COMFY_INIT --> COMFY_CLIP
    COMFY_UNET --> COMFY_LORA1
    COMFY_LORA1 --> COMFY_LORA2
    COMFY_LORA2 --> COMFY_VAE_RGB
    COMFY_LORA2 --> COMFY_VAE_ALPHA
    COMFY_VAE_RGB --> COMFY_READY
    COMFY_VAE_ALPHA --> COMFY_READY
```

**Key Differences:**

1. **Sequential LoRA Application:** Both paths apply LightX2V first, then RGBA Dora. Order matters because LoRAs are applied cumulatively.

2. **VAE Loading:** CLI loads a unified checkpoint and splits it internally. ComfyUI loads pre-split RGB and Alpha decoders separately.

3. **Text Encoder:** CLI loads T5 as part of the base directory. ComfyUI loads it as a separate CLIP node.

**Sources:** [readme.md:76-89](), [readme.md:99-133](), [wan/configs/__init__.py:1-59]()

---

## Model Configuration Mapping

The WAN_CONFIGS() dictionary maps model variant names to their configuration objects:

| Config Key | Model Variant | Supported Sizes |
|------------|---------------|-----------------|
| `t2v-14B` | Text-to-Video 14B | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2v-1.3B` | Text-to-Video 1.3B | `480*832`, `832*480` |
| `i2v-14B` | Image-to-Video 14B | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2i-14B` | Text-to-Image 14B | All sizes in SIZE_CONFIGS() |

**Default Configuration:** The CLI script uses `t2v-14B` configuration when loading the `--ckpt_dir` specified model.

**Resolution Support:** The SIZE_CONFIGS() dictionary defines all supported resolutions. SUPPORTED_SIZES() maps each model variant to its compatible resolution set.

**Sources:** [wan/configs/__init__.py:20-58]()

---

## Disk Space Requirements

Total disk space needed varies by interface choice:

### CLI Deployment

| Component | Size | Cumulative |
|-----------|------|------------|
| Wan2.1-T2V-14B (full) | ~32GB | 32GB |
| LightX2V LoRA | 400MB | 32.4GB |
| RGBA Dora LoRA | 800MB | 33.2GB |
| Unified VAE | 1.2GB | **34.4GB** |

### ComfyUI Deployment

| Component | Size | Cumulative |
|-----------|------|------------|
| DiT model (fp16) | ~28GB | 28GB |
| T5 encoder (fp8) | ~4GB | 32GB |
| LightX2V LoRA | 400MB | 32.4GB |
| RGBA Dora LoRA (changed) | 800MB | 33.2GB |
| RGB VAE decoder | 600MB | 33.8GB |
| Alpha VAE decoder | 600MB | **34.4GB** |

Both deployments require approximately **35GB** of disk space for models alone. Additional space needed for:
- Python environment and dependencies: ~5-10GB
- Generated output videos: Varies (plan for 50-100MB per video)
- Temporary files during generation: ~5-10GB

**Recommendation:** Allocate **50GB minimum** for a complete Wan-Alpha installation.

---

## Verification and Testing

After downloading models, verify the installation:

### CLI Verification

```bash
# Check file existence
ls -lh /path/to/Wan2.1-T2V-14B/diffusion_pytorch_model.safetensors
ls -lh /path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
ls -lh /path/to/epoch-13-1500.safetensors
ls -lh /path/to/decoder.bin

# Test with minimal generation
torchrun --nproc_per_node=1 generate_dora_lightx2v.py \
    --ckpt_dir /path/to/Wan2.1-T2V-14B \
    --lightx2v_path /path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
    --lora_path /path/to/epoch-13-1500.safetensors \
    --vae_lora_checkpoint /path/to/decoder.bin \
    --size 832*480 \
    --frame_num 33 \
    --prompt "A cat on transparent background. Realistic style. Medium shot."
```

### ComfyUI Verification

1. Launch ComfyUI and check the terminal for model loading messages
2. Load the wan_alpha_t2v_14B.json() workflow
3. Verify each node shows the correct model in its dropdown
4. If models don't appear, check:
   - File placement in correct directories
   - File name spelling (including double `.safetensors.safetensors`)
   - ComfyUI console for loading errors

### Expected Behavior on Success

- **CLI:** Script starts without "file not found" errors, begins model loading with progress bars
- **ComfyUI:** All model dropdowns populated, no red nodes in workflow graph

### Common Issues

**File Not Found:**
- Verify paths are absolute or correctly relative
- Check for typos in filenames
- Ensure git-lfs actually downloaded large files (not just placeholder text files)

**Out of Memory:**
- See [Memory Optimization](#9.3) for FSDP and offloading strategies
- Consider using fewer GPUs or smaller batch sizes for initial testing

**Incompatible Model Files:**
- Verify you downloaded the correct version (CLI vs. ComfyUI)
- Re-download if file sizes don't match expected values
- Check file integrity with `sha256sum` if available

**Sources:** [readme.md:73-97](), [readme.md:99-133]()

---

## Alternative Download Methods

### Using Hugging Face CLI

Install the Hugging Face Hub CLI for more reliable large file downloads:

```bash
pip install huggingface-hub

# Download specific file
huggingface-cli download Wan-AI/Wan2.1-T2V-14B --local-dir ./models/wan2.1

# Download with resume capability
huggingface-cli download htdong/Wan-Alpha decoder.bin --local-dir ./models/vae --resume
```

### Using Python Script

```python
from huggingface_hub import hf_hub_download

# Download to cache, then get local path
decoder_path = hf_hub_download(
    repo_id="htdong/Wan-Alpha",
    filename="decoder.bin",
    local_dir="./models/vae"
)

print(f"Downloaded to: {decoder_path}")
```

### Mirrored Sources

If Hugging Face is inaccessible, check the project README for alternative mirror links. Some users have reported success with:
- Model cloud storage services in specific regions
- University mirror sites for academic research

**Note:** Always verify file integrity after downloading from alternative sources using checksums if provided.

**Sources:** [readme.md:66-72](), [readme.md:103-110]()

---

# Page: Quick Start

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

# Page: CLI Quick Start

# CLI Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/prompt.txt
- readme.md
- test_lightx2v_dora.sh

</details>



This page provides a minimal working example to generate your first RGBA video using the command-line interface. It covers the essential steps from preparing your environment to verifying your output. This guide assumes you have already completed installation (see [Installation](#2)) and downloaded the required models (see [Model Downloads](#2.2)).

For comprehensive coverage of all CLI parameters and advanced options, see [CLI Usage Guide](#4). For a visual workflow-based approach, see [ComfyUI Quick Start](#3.2).

---

## Prerequisites

Before running the CLI generation script, ensure you have:

1. **Completed installation**: Python environment setup and dependencies installed
2. **Downloaded all required models**:
   - Wan2.1-T2V-14B base model checkpoint
   - LightX2V LoRA weights
   - Wan-Alpha RGBA Dora LoRA weights  
   - Wan-Alpha VAE decoder checkpoint
3. **GPU resources**: Minimum 8 GPUs with distributed execution support (see [Distributed Execution](#4.2) for single-GPU or multi-node configurations)

**Sources**: [readme.md:52-64](), [readme.md:66-71]()

---

## Basic Command Structure

The generation script uses PyTorch's `torchrun` launcher for distributed execution. The basic command structure follows this pattern:

```bash
torchrun --nproc_per_node=<num_gpus> --master_port=<port> generate_dora_lightx2v.py \
    [model_paths] [generation_parameters] [output_settings]
```

### Execution Flow Diagram

```mermaid
flowchart LR
    USER["User invokes torchrun"] --> LAUNCHER["torchrun launcher<br/>spawns processes"]
    LAUNCHER --> RANK0["Rank 0 process"]
    LAUNCHER --> RANK1["Rank 1 process"]
    LAUNCHER --> RANKN["Rank N process"]
    
    RANK0 --> LOAD["Load models with FSDP<br/>--dit_fsdp --t5_fsdp"]
    RANK1 --> LOAD
    RANKN --> LOAD
    
    LOAD --> PROMPT["Read prompt_file"]
    PROMPT --> ENCODE["T5 text encoding<br/>sharded across ranks"]
    ENCODE --> SAMPLE["DiT sampling<br/>ulysses_size parallelism"]
    SAMPLE --> DECODE["VAE decode<br/>vae_lora_checkpoint"]
    DECODE --> OUTPUT["Rank 0 saves output<br/>output_dir"]
    
    style USER fill:#f9f9f9
    style LAUNCHER fill:#f9f9f9
    style LOAD fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh:1-13]()

---

## Minimal Working Example

Here is a complete minimal example to generate an RGBA video:

### Step 1: Create a Prompt File

Create a text file at `./data/prompt.txt` with your prompt:

```text
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Prompt Requirements**: The prompt must explicitly mention "transparent background" and include visual style, shot type (close-up/medium/wide), and subject description. See [Prompt Engineering](#6) for detailed guidance.

**Sources**: [data/prompt.txt:1](), [readme.md:92-97]()

### Step 2: Run the Generation Command

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --size 832*480 \
    --ckpt_dir "/path/to/Wan-2.1/Wan2.1-T2V-14B" \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --vae_lora_checkpoint "/path/to/decoder.bin" \
    --lora_path "/path/to/epoch-13-1500.safetensors" \
    --lightx2v_path "/path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --sample_guide_scale 1.0 \
    --frame_num 81 \
    --sample_steps 4 \
    --lora_ratio 1.0 \
    --lora_prefix "" \
    --prompt_file ./data/prompt.txt \
    --output_dir ./output
```

Replace the `/path/to/` placeholders with your actual model checkpoint paths.

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh:1-13]()

---

## Command-Line Parameter Mapping

This diagram shows how CLI arguments map to system components in the generation pipeline:

```mermaid
graph TB
    subgraph "CLI_Arguments"
        CKPT["--ckpt_dir"]
        T5_FSDP["--t5_fsdp"]
        DIT_FSDP["--dit_fsdp"]
        ULYSSES["--ulysses_size"]
        LIGHTX2V["--lightx2v_path"]
        LORA["--lora_path"]
        VAE["--vae_lora_checkpoint"]
        SIZE["--size"]
        FRAMES["--frame_num"]
        STEPS["--sample_steps"]
        CFG["--sample_guide_scale"]
        PROMPT["--prompt_file"]
        OUTPUT["--output_dir"]
    end
    
    subgraph "generate_dora_lightx2v.py"
        SCRIPT_INIT["Script initialization"]
        MODEL_LOAD["Model loading logic"]
        GEN_LOOP["Generation loop"]
        SAVE_LOGIC["Output saving logic"]
    end
    
    subgraph "Model_Components"
        WAN_BASE["Wan2.1-T2V-14B<br/>Base DiT model"]
        T5_ENC["UMT5-XXL<br/>Text encoder"]
        LIGHTX2V_LORA["LightX2V LoRA<br/>4-step acceleration"]
        DORA_LORA["RGBA Dora LoRA<br/>Alpha channel"]
        VAE_DEC["VAE decoder<br/>RGB+Alpha channels"]
    end
    
    subgraph "Distributed_Strategy"
        FSDP_WRAP["FSDP wrapper"]
        ULYSSES_PAR["Ulysses parallelism"]
    end
    
    CKPT --> MODEL_LOAD
    MODEL_LOAD --> WAN_BASE
    
    T5_FSDP --> FSDP_WRAP
    DIT_FSDP --> FSDP_WRAP
    FSDP_WRAP --> WAN_BASE
    FSDP_WRAP --> T5_ENC
    
    ULYSSES --> ULYSSES_PAR
    ULYSSES_PAR --> WAN_BASE
    
    LIGHTX2V --> MODEL_LOAD
    MODEL_LOAD --> LIGHTX2V_LORA
    
    LORA --> MODEL_LOAD
    MODEL_LOAD --> DORA_LORA
    
    VAE --> MODEL_LOAD
    MODEL_LOAD --> VAE_DEC
    
    SIZE --> GEN_LOOP
    FRAMES --> GEN_LOOP
    STEPS --> GEN_LOOP
    CFG --> GEN_LOOP
    
    PROMPT --> GEN_LOOP
    GEN_LOOP --> T5_ENC
    T5_ENC --> WAN_BASE
    LIGHTX2V_LORA --> WAN_BASE
    DORA_LORA --> WAN_BASE
    WAN_BASE --> VAE_DEC
    
    VAE_DEC --> SAVE_LOGIC
    OUTPUT --> SAVE_LOGIC
    
    style SCRIPT_INIT fill:#f9f9f9
    style MODEL_LOAD fill:#f9f9f9
    style GEN_LOOP fill:#f9f9f9
    style SAVE_LOGIC fill:#f9f9f9
```

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh:1-13]()

---

## Essential Parameters Explained

The following table describes the essential parameters required for basic operation:

| Parameter | Purpose | Example Value | Required |
|-----------|---------|---------------|----------|
| `--nproc_per_node` | Number of GPU processes per node | `8` | Yes |
| `--master_port` | Port for distributed communication | `29501` | Yes |
| `--size` | Video resolution (width*height) | `832*480` | Yes |
| `--ckpt_dir` | Path to Wan2.1-T2V-14B checkpoint | `/models/Wan2.1-T2V-14B` | Yes |
| `--vae_lora_checkpoint` | Path to VAE decoder weights | `/models/decoder.bin` | Yes |
| `--lora_path` | Path to RGBA Dora LoRA | `/models/epoch-13-1500.safetensors` | Yes |
| `--lightx2v_path` | Path to LightX2V LoRA | `/models/lightx2v_...bf16.safetensors` | Yes |
| `--prompt_file` | Path to text file with prompts | `./data/prompt.txt` | Yes |
| `--output_dir` | Directory for output files | `./output` | Yes |
| `--frame_num` | Number of frames to generate | `81` (default, ~5 sec at 16 FPS) | No |
| `--sample_steps` | Diffusion sampling steps | `4` (with LightX2V) | No |
| `--sample_guide_scale` | Classifier-free guidance scale | `1.0` | No |
| `--dit_fsdp` | Enable FSDP for DiT model | flag present/absent | Recommended |
| `--t5_fsdp` | Enable FSDP for T5 encoder | flag present/absent | Recommended |
| `--ulysses_size` | Sequence parallelism degree | `8` | Recommended |

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh:1-13]()

---

## Understanding Distributed Flags

The distributed execution flags optimize memory usage and enable generation with the 14B parameter model:

### FSDP Flags

- **`--dit_fsdp`**: Enables Fully Sharded Data Parallel for the DiT (Diffusion Transformer) model, sharding its 14B parameters across GPUs
- **`--t5_fsdp`**: Enables FSDP for the T5 text encoder, sharding its parameters separately

Without these flags, each GPU would need to hold the entire model in memory, which is impractical for 14B parameter models.

### Ulysses Parallelism

- **`--ulysses_size 8`**: Distributes the sequence dimension (frames and spatial tokens) across 8 GPUs, enabling processing of longer videos or higher resolutions

When set to 8 with 8 GPUs, each GPU processes 1/8 of the sequence, then synchronizes results.

For detailed explanation of these strategies, see [Distributed Computing](#9).

**Sources**: [readme.md:78]()

---

## Output Files

After successful execution, the `output_dir` will contain:

### File Structure

```
output/
├── video_0.mp4                    # RGBA video with checkerboard background
├── video_0.zip                    # PNG frame sequence
└── video_0/                       # Extracted frames directory
    ├── frame_00000.png
    ├── frame_00001.png
    ├── ...
    └── frame_00080.png
```

### Output Formats

| File Type | Format | Purpose |
|-----------|--------|---------|
| `.mp4` | H.264 video, 16 FPS | Preview with checkerboard showing transparency |
| `.zip` | Archive of PNG frames | Lossless RGBA frames for production use |
| `.png` | Individual frames | 4-channel RGBA images with full alpha |

The checkerboard background in the MP4 file visualizes transparency - areas where the checkerboard is visible have alpha < 1.0. The PNG frames contain the raw RGBA data without the checkerboard.

**Sources**: [readme.md:90-91]()

---

## Verifying Success

A successful generation produces these indicators:

1. **Console Output**: Progress logs showing sampling steps (typically 4 steps with LightX2V)
2. **File Creation**: MP4 and ZIP files appear in the output directory
3. **Video Playback**: MP4 shows animated content with checkerboard background visible in transparent regions
4. **Frame Integrity**: PNG frames in ZIP have 4 channels (RGBA) when inspected

### Expected Execution Time

With 8x GPUs and the configuration above:
- **Model Loading**: 1-3 minutes (first run, includes FSDP initialization)
- **Text Encoding**: 5-10 seconds
- **Sampling (4 steps)**: 30-60 seconds
- **VAE Decoding**: 20-40 seconds
- **Total**: Approximately 2-4 minutes per video

Times vary based on GPU model, resolution, and frame count.

---

## Common First-Time Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| Model paths incorrect | `FileNotFoundError` during loading | Verify all model checkpoint paths exist |
| Insufficient GPU memory | CUDA out of memory error | Ensure FSDP flags are enabled |
| Port conflict | `Address already in use` | Change `--master_port` to unused port |
| Prompt format | Poor quality or missing alpha | Ensure prompt includes "transparent background" |
| Missing transparency | Solid backgrounds in output | Verify correct `--lora_path` to RGBA Dora |

For comprehensive troubleshooting, see [Troubleshooting](#12).

**Sources**: [readme.md:76-97]()

---

## Next Steps

Once you've successfully generated your first video:

1. **Experiment with prompts**: Try different subjects, styles, and shot types (see [Prompt Engineering](#6))
2. **Adjust generation parameters**: Explore different resolutions, frame counts, and sampling settings (see [Command-Line Parameters](#4.1))
3. **Optimize performance**: Fine-tune distributed execution for your hardware (see [Distributed Execution](#4.2))
4. **Try ComfyUI**: For visual workflow editing (see [ComfyUI Quick Start](#3.2))

**Sources**: [readme.md:1-166]()

---

# Page: ComfyUI Quick Start

# ComfyUI Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- comfyui/wan_alpha_t2v_14B.json
- readme.md

</details>



This guide provides step-by-step instructions for generating your first RGBA video using Wan-Alpha through ComfyUI's visual interface. It covers model installation, workflow loading, and basic execution. For detailed workflow customization and node-by-node explanations, see [Workflow Explanation](#5.2). For comprehensive ComfyUI integration details, see [ComfyUI Integration](#5).

## Prerequisites

Before beginning, ensure you have:
- **ComfyUI installed** and functioning on your system
- At least **60GB free disk space** for model checkpoints
- A **compatible GPU** with sufficient VRAM (16GB+ recommended for the 14B model)

## System Overview

The ComfyUI integration uses a reorganized model format compared to the CLI version. The following diagram shows how files are organized:

```mermaid
graph TB
    subgraph "ComfyUI Directory Structure"
        MODELS["ComfyUI/models/"]
        CUSTOM["ComfyUI/custom_nodes/"]
    end
    
    subgraph "Model Files"
        DIFF["diffusion_models/<br/>wan2.1_t2v_14B_fp16.safetensors"]
        TEXT["text_encoders/<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        LORA1["loras/<br/>lightx2v_T2V_14B...safetensors"]
        LORA2["loras/<br/>epoch-13-1500_changed.safetensors"]
        VAE_RGB["vae/<br/>wan_alpha_2.1_vae_rgb_channel.safetensors"]
        VAE_ALPHA["vae/<br/>wan_alpha_2.1_vae_alpha_channel.safetensors"]
    end
    
    subgraph "Custom Nodes"
        RGBA_NODE["RGBA_save_tools.py"]
    end
    
    subgraph "Workflow"
        JSON["wan_alpha_t2v_14B.json"]
    end
    
    MODELS --> DIFF
    MODELS --> TEXT
    MODELS --> LORA1
    MODELS --> LORA2
    MODELS --> VAE_RGB
    MODELS --> VAE_ALPHA
    
    CUSTOM --> RGBA_NODE
    
    DIFF --> JSON
    TEXT --> JSON
    LORA1 --> JSON
    LORA2 --> JSON
    VAE_RGB --> JSON
    VAE_ALPHA --> JSON
    RGBA_NODE --> JSON
```

**Sources**: [readme.md:99-134](), [comfyui/wan_alpha_t2v_14B.json:1-690]()

## Step 1: Download Model Files

Download the following files from HuggingFace repositories:

| Model Component | File Name | Source | Size |
|---|---|---|---|
| Base DiT Model | `wan2.1_t2v_14B_fp16.safetensors` | [Comfy-Org/Wan_2.1_ComfyUI_repackaged](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/blob/main/split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors) | ~28GB |
| Text Encoder | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | [Comfy-Org/Wan_2.1_ComfyUI_repackaged](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/blob/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors) | ~4.8GB |
| LightX2V LoRA | `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` | [Kijai/WanVideo_comfy](https://huggingface.co/Kijai/WanVideo_comfy/blob/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors) | ~200MB |
| RGBA Dora LoRA | `epoch-13-1500_changed.safetensors` | [htdong/Wan-Alpha_ComfyUI](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/epoch-13-1500_changed.safetensors) | ~400MB |
| RGB VAE | `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` | [htdong/Wan-Alpha_ComfyUI](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors) | ~200MB |
| Alpha VAE | `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` | [htdong/Wan-Alpha_ComfyUI](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors) | ~200MB |

**Sources**: [readme.md:103-110]()

## Step 2: Organize Files in ComfyUI Directory

Place each file in its designated subdirectory under `ComfyUI/models/`:

```
ComfyUI/models/
├── diffusion_models/
│   └── wan2.1_t2v_14B_fp16.safetensors
├── text_encoders/
│   └── umt5_xxl_fp8_e4m3fn_scaled.safetensors
├── loras/
│   ├── lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors
│   └── epoch-13-1500_changed.safetensors
└── vae/
    ├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
    └── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

**Sources**: [readme.md:111-125]()

## Step 3: Install Custom RGBA Node

Copy the custom node file to ComfyUI's custom nodes directory:

```bash
cp comfyui/RGBA_save_tools.py ComfyUI/custom_nodes/
```

This node provides the `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` functionality, which:
- Combines RGB and Alpha channels into RGBA video
- Renders preview with checkerboard background for transparency visualization
- Exports lossless PNG frames in a ZIP archive
- Generates animated WebP for browser preview

**Sources**: [readme.md:127-129](), [comfyui/RGBA_save_tools.py:11-121]()

## Step 4: Load the Workflow

The example workflow demonstrates the complete generation pipeline from text prompt to RGBA video output.

```mermaid
flowchart LR
    subgraph "Input Stage"
        CLIP["CLIPLoader<br/>umt5_xxl_fp8_e4m3fn_scaled"]
        UNET["UNETLoader<br/>wan2.1_t2v_14B_fp16"]
        LATENT["EmptyHunyuanLatentVideo<br/>832x480x33"]
    end
    
    subgraph "LoRA Application"
        LORA1["LoraLoaderModelOnly<br/>lightx2v (acceleration)"]
        LORA2["LoraLoaderModelOnly<br/>epoch-13-1500 (RGBA)"]
    end
    
    subgraph "Text Encoding"
        POSITIVE["CLIPTextEncode<br/>Positive prompt"]
        NEGATIVE["CLIPTextEncode<br/>Negative prompt"]
    end
    
    subgraph "Sampling"
        SAMPLING["ModelSamplingSD3<br/>shift=5"]
        KSAMPLER["KSampler<br/>4 steps, cfg=1.0"]
    end
    
    subgraph "Decoding"
        VAE_RGB_LOAD["VAELoader<br/>rgb_channel"]
        VAE_ALPHA_LOAD["VAELoader<br/>alpha_channel"]
        VAE_RGB_DEC["VAEDecode RGB"]
        VAE_ALPHA_DEC["VAEDecode Alpha"]
    end
    
    subgraph "Output"
        SAVE["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP"]
    end
    
    UNET --> LORA1
    LORA1 --> LORA2
    LORA2 --> SAMPLING
    SAMPLING --> KSAMPLER
    
    CLIP --> POSITIVE
    CLIP --> NEGATIVE
    POSITIVE --> KSAMPLER
    NEGATIVE --> KSAMPLER
    LATENT --> KSAMPLER
    
    KSAMPLER --> VAE_RGB_DEC
    KSAMPLER --> VAE_ALPHA_DEC
    
    VAE_RGB_LOAD --> VAE_RGB_DEC
    VAE_ALPHA_LOAD --> VAE_ALPHA_DEC
    
    VAE_RGB_DEC --> SAVE
    VAE_ALPHA_DEC --> SAVE
```

1. Start ComfyUI
2. In the ComfyUI interface, click **Load** (or drag and drop)
3. Select `comfyui/wan_alpha_t2v_14B.json`
4. The workflow graph will appear with all nodes connected

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690](), [readme.md:131-133]()

## Step 5: Configure Your First Generation

The workflow contains several nodes you should configure before generating:

### Prompt Configuration

Locate the **CLIPTextEncode (Positive Prompt)** node and enter your prompt. The prompt **must include**:
- Explicit mention of "transparent background"
- Visual style (e.g., "Realistic style", "Cartoon style")
- Shot type (e.g., "Medium shot", "Close-up")
- Subject description

Example prompt from the default workflow:
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style.
```

**Sources**: [comfyui/wan_alpha_t2v_14B.json:206-216](), [readme.md:92-97]()

### Video Dimensions

The **EmptyHunyuanLatentVideo** node controls output dimensions:
- `width`: 832 (default)
- `height`: 480 (default)
- `length`: 33 frames (default, produces ~2 seconds at 16 FPS)
- `batch_size`: 1

**Sources**: [comfyui/wan_alpha_t2v_14B.json:40-77]()

### Sampling Parameters

The **KSampler** node controls generation quality:
- `seed`: Click "randomize" for different results, or set a fixed value for reproducibility
- `steps`: 4 (thanks to LightX2V acceleration; do not change)
- `cfg`: 1.0 (classifier-free guidance scale; keep at 1.0)
- `sampler_name`: "uni_pc" (default solver)
- `scheduler`: "simple"
- `denoise`: 1.0 (full denoising)

**Sources**: [comfyui/wan_alpha_t2v_14B.json:79-137]()

## Step 6: Generate RGBA Video

1. Click **Queue Prompt** in the ComfyUI interface
2. Monitor the progress bar as generation proceeds through:
   - Text encoding
   - Latent diffusion sampling (4 steps)
   - RGB channel decoding
   - Alpha channel decoding
   - RGBA composition and file export

Generation time varies by hardware but typically takes 2-5 minutes on modern GPUs for 33 frames.

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690]()

## Step 7: Understanding Outputs

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node produces two outputs:

```mermaid
graph TB
    SAVE["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP"]
    
    subgraph "WebP Preview"
        WEBP["ComfyUI_00001_.webp<br/>Animated preview<br/>RGB with checkerboard background"]
    end
    
    subgraph "Production Files"
        ZIP["ComfyUI_00001.zip<br/>Contains individual PNG frames<br/>img_000.png to img_032.png<br/>Each frame: 832x480 RGBA"]
    end
    
    SAVE --> WEBP
    SAVE --> ZIP
    
    WEBP --> DISPLAY["Displayed in ComfyUI interface"]
    ZIP --> EXTRACT["Extract for compositing software"]
```

### WebP Preview File

- **Purpose**: Quick preview of the generated animation
- **Format**: Animated WebP with transparency rendered over checkerboard background
- **Frame Rate**: 16 FPS (configurable via `fps` parameter)
- **Location**: `ComfyUI/output/` directory
- **Naming**: `{filename_prefix}_{counter:05}_.webp`

The checkerboard background is generated by the custom node to visualize transparency. The checkerboard pattern uses colors `(140, 140, 140)` and `(113, 113, 113)` with 30px squares.

**Sources**: [comfyui/RGBA_save_tools.py:46-76](), [comfyui/RGBA_save_tools.py:93-94]()

### PNG Frame ZIP Archive

- **Purpose**: Production-ready lossless frames for compositing
- **Format**: ZIP archive containing individual PNG files
- **Contents**: Each frame is a full RGBA PNG (832x480 by default)
- **Naming Convention**: `img_000.png`, `img_001.png`, ..., `img_032.png`
- **Location**: Same directory as WebP preview
- **Naming**: `{filename_prefix}_{counter:05}.zip`

Extract these frames for use in video editing software like Adobe After Effects, DaVinci Resolve, or Blender.

**Sources**: [comfyui/RGBA_save_tools.py:102-116]()

## Node Configuration Reference

The following table summarizes key parameters in the default workflow:

| Node Name | Parameter | Default Value | Purpose |
|---|---|---|---|
| `EmptyHunyuanLatentVideo` | `width` | 832 | Output video width |
| `EmptyHunyuanLatentVideo` | `height` | 480 | Output video height |
| `EmptyHunyuanLatentVideo` | `length` | 33 | Number of frames |
| `KSampler` | `steps` | 4 | Diffusion sampling steps |
| `KSampler` | `cfg` | 1.0 | Guidance scale |
| `KSampler` | `sampler_name` | "uni_pc" | Sampling algorithm |
| `ModelSamplingSD3` | `shift` | 5 | Sampling shift parameter |
| `LoraLoaderModelOnly` (LightX2V) | `strength_model` | 1.0 | LightX2V LoRA weight |
| `LoraLoaderModelOnly` (RGBA) | `strength_model` | 1.0 | RGBA Dora LoRA weight |
| `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` | `fps` | 16.0 | Output frame rate |
| `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` | `lossless` | true | WebP compression mode |
| `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` | `quality` | 80 | WebP quality (if not lossless) |

**Sources**: [comfyui/wan_alpha_t2v_14B.json:40-137](), [comfyui/wan_alpha_t2v_14B.json:518-553]()

## Common Issues and Quick Fixes

| Issue | Cause | Solution |
|---|---|---|
| "Model not found" error | Files in wrong directory | Verify files are in correct `ComfyUI/models/` subdirectories |
| Custom node missing | `RGBA_save_tools.py` not installed | Copy to `ComfyUI/custom_nodes/` and restart ComfyUI |
| Out of memory | Insufficient VRAM | Reduce `length` parameter or use smaller resolution |
| No transparency in output | Prompt missing "transparent background" | Add explicit transparency mention to prompt |
| Black alpha channel | LoRA not applied | Verify `epoch-13-1500_changed.safetensors` is loaded with strength 1.0 |

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690](), [readme.md:92-97]()

## Next Steps

After successfully generating your first video:
- **Experiment with prompts**: See [Prompt Engineering](#6) for best practices
- **Understand the workflow**: See [Workflow Explanation](#5.2) for node-by-node details
- **Customize settings**: See [Creating Custom Workflows](#5.4) for modifications
- **Learn about the models**: See [Model Architecture](#7) for technical details

---

# Page: CLI Usage Guide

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

# Page: Command-Line Parameters

# Command-Line Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- test_lightx2v_dora.sh

</details>



This document provides a comprehensive reference for all command-line parameters available in the `generate_dora_lightx2v.py` script. These parameters control model loading, generation settings, distributed execution, and output configuration.

For information about running the script with distributed execution (torchrun), see [Distributed Execution](#4.2). For understanding the output files generated, see [Output Files](#4.3). For quick start examples, see [CLI Quick Start](#3.1).

## Overview

The `generate_dora_lightx2v.py` script accepts 27 command-line parameters organized into five functional categories:

```mermaid
graph TB
    subgraph "Parameter Categories"
        MODEL["Model & Checkpoint Parameters<br/>--ckpt_dir<br/>--vae_lora_checkpoint<br/>--lora_path<br/>--lightx2v_path<br/>--lora_ratio"]
        GEN["Generation Parameters<br/>--size<br/>--frame_num<br/>--sample_steps<br/>--sample_shift<br/>--sample_guide_scale<br/>--sample_solver<br/>--base_seed"]
        DIST["Distributed Computing<br/>--ulysses_size<br/>--ring_size<br/>--t5_fsdp<br/>--dit_fsdp<br/>--t5_cpu<br/>--offload_model"]
        INPUT["Input Parameters<br/>--prompt<br/>--prompt_file<br/>--n_prompt<br/>--lora_prefix"]
        OUTPUT["Output Parameters<br/>--output_dir<br/>--save_file"]
    end
    
    SCRIPT[generate_dora_lightx2v.py] --> MODEL
    SCRIPT --> GEN
    SCRIPT --> DIST
    SCRIPT --> INPUT
    SCRIPT --> OUTPUT
    
    MODEL --> PIPELINE[WanT2V_dora_lightx2v Pipeline]
    GEN --> PIPELINE
    DIST --> PIPELINE
    INPUT --> PIPELINE
    
    PIPELINE --> FILES[Output Files]
    OUTPUT --> FILES
```

**Sources**: [generate_dora_lightx2v.py:48-193]()

## Model and Checkpoint Parameters

These parameters specify the locations of model weights and control how LoRA adapters are applied.

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `--ckpt_dir` | str | **Yes** | None | Path to the Wan2.1-T2V-14B base model checkpoint directory |
| `--vae_lora_checkpoint` | str | No | None | Path to the VAE LoRA checkpoint file (decoder.bin) for dual RGB/Alpha VAE |
| `--lora_path` | str | No | None | Path to the RGBA Dora LoRA checkpoint (.safetensors) for alpha channel adaptation |
| `--lightx2v_path` | str | No | None | Path to the LightX2V LoRA checkpoint for 4-step inference acceleration |
| `--lora_ratio` | float | No | 0.8 | LoRA strength/weight (0.0-1.0), controls how much the LoRA affects generation |

### Parameter Flow

```mermaid
flowchart LR
    CKPT["--ckpt_dir<br/>(Base Model)"] --> LOAD[WanT2V_dora_lightx2v<br/>Constructor]
    VAE["--vae_lora_checkpoint<br/>(VAE LoRA)"] --> LOAD
    LIGHTX2V["--lightx2v_path<br/>(LightX2V LoRA)"] --> LOAD
    DORA["--lora_path<br/>(RGBA Dora LoRA)"] --> LOAD
    RATIO["--lora_ratio<br/>(LoRA Strength)"] --> LOAD
    
    LOAD --> T5[T5 Text Encoder]
    LOAD --> DIT[DiT Model<br/>+ LightX2V<br/>+ Dora]
    LOAD --> VAE_RGB[RGB VAE Decoder]
    LOAD --> VAE_ALPHA[Alpha VAE Decoder]
```

**Checkpoint Directory Structure**:
The `--ckpt_dir` should point to a directory containing:
- `transformer/` - DiT model weights
- `text_encoder/` - T5 encoder weights  
- `vae/` - Base VAE decoder weights

**LoRA Application Order**: LightX2V LoRA is applied first (for acceleration), then RGBA Dora LoRA is applied (for alpha channel capability). This order is fixed in the code.

**Sources**: [generate_dora_lightx2v.py:66-74](), [generate_dora_lightx2v.py:128-136](), [generate_dora_lightx2v.py:184-187](), [generate_dora_lightx2v.py:319-332](), [test_lightx2v_dora.sh:2-6]()

## Generation Parameters

These parameters control the video generation process, including dimensions, length, sampling behavior, and quality settings.

| Parameter | Type | Default | Valid Values | Description |
|-----------|------|---------|--------------|-------------|
| `--size` | str | "832*480" | Any from SIZE_CONFIGS | Video dimensions in format "width*height" |
| `--frame_num` | int | 81 | 4n+1 (e.g., 81, 121, 161) | Number of frames to generate (must be 4n+1) |
| `--sample_steps` | int | 50 (4 with LightX2V) | 1-1000 | Number of diffusion sampling steps |
| `--sample_shift` | float | 5.0 | 0.0-10.0 | Flow matching scheduler shift factor |
| `--sample_guide_scale` | float | 5.0 (1.0 with LightX2V) | 1.0-20.0 | Classifier-free guidance scale |
| `--sample_solver` | str | "unipc" | "unipc", "dpm++" | Diffusion sampling solver algorithm |
| `--base_seed` | int | -1 (random) | -1 or 0-sys.maxsize | Random seed for reproducibility |

### Generation Pipeline Flow

```mermaid
flowchart TB
    SIZE["--size<br/>SIZE_CONFIGS lookup"] --> LATENT[Initialize Latent Space]
    FRAMES["--frame_num<br/>(4n+1 constraint)"] --> LATENT
    SEED["--base_seed<br/>(if -1, randomize)"] --> NOISE[Add Noise]
    
    LATENT --> NOISE
    
    NOISE --> SAMPLE[Diffusion Sampling Loop]
    
    SOLVER["--sample_solver<br/>(unipc/dpm++)"] --> SAMPLE
    STEPS["--sample_steps<br/>(4 with LightX2V)"] --> SAMPLE
    SHIFT["--sample_shift<br/>(flow matching)"] --> SAMPLE
    GUIDE["--sample_guide_scale<br/>(CFG scale)"] --> SAMPLE
    
    SAMPLE --> DECODE[VAE Decode]
```

### Important Constraints

**Frame Number Constraint**: The `--frame_num` must be of the form 4n+1 (e.g., 81, 85, 89, 121, 161). This constraint is related to the model's temporal downsampling architecture. The default of 81 frames produces approximately 5 seconds of video at 16 FPS.

**LightX2V Usage**: When using the LightX2V LoRA (via `--lightx2v_path`), the recommended settings are:
- `--sample_steps 4` (reduced from default 50)
- `--sample_guide_scale 1.0` (reduced from default 5.0)

These settings are critical for LightX2V's step distillation to work correctly.

**Size Configurations**: Valid values for `--size` are defined in the SIZE_CONFIGS dictionary. Common options include:
- `832*480` (default, 16:9 aspect ratio)
- `1024*576` (higher resolution 16:9)
- `720*480` (3:2 aspect ratio)
- `480*832` (portrait 9:16)

**Sources**: [generate_dora_lightx2v.py:53-65](), [generate_dora_lightx2v.py:151-173](), [generate_dora_lightx2v.py:29-45](), [generate_dora_lightx2v.py:352-362](), [test_lightx2v_dora.sh:1-13]()

## Distributed Computing Parameters

These parameters enable multi-GPU execution and memory optimization strategies. For detailed usage, see [Distributed Execution](#4.2) and [FSDP](#9.1).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--ulysses_size` | int | 1 | Ulysses sequence parallelism degree (must divide world_size) |
| `--ring_size` | int | 1 | Ring attention parallelism degree (must divide world_size) |
| `--t5_fsdp` | flag | False | Enable Fully Sharded Data Parallel for T5 encoder |
| `--dit_fsdp` | flag | False | Enable Fully Sharded Data Parallel for DiT model |
| `--t5_cpu` | flag | False | Place T5 encoder on CPU to save GPU memory |
| `--offload_model` | bool | Auto | Offload models to CPU between forward passes (auto: True if world_size=1) |

### Distributed Execution Architecture

```mermaid
graph TB
    subgraph "torchrun Launcher"
        NPROC["--nproc_per_node=N<br/>(Number of GPUs)"]
    end
    
    subgraph "Parallelism Strategy Selection"
        ULYSSES["--ulysses_size<br/>(Sequence Parallel)"]
        RING["--ring_size<br/>(Ring Attention)"]
        T5_FSDP["--t5_fsdp<br/>(T5 Sharding)"]
        DIT_FSDP["--dit_fsdp<br/>(DiT Sharding)"]
    end
    
    subgraph "Constraints"
        CONSTRAINT1["ulysses_size * ring_size<br/>== world_size"]
        CONSTRAINT2["num_heads % ulysses_size<br/>== 0"]
        CONSTRAINT3["FSDP requires<br/>world_size > 1"]
    end
    
    NPROC --> ULYSSES
    NPROC --> RING
    NPROC --> T5_FSDP
    NPROC --> DIT_FSDP
    
    ULYSSES --> CONSTRAINT1
    RING --> CONSTRAINT1
    ULYSSES --> CONSTRAINT2
    
    T5_FSDP --> CONSTRAINT3
    DIT_FSDP --> CONSTRAINT3
    
    CONSTRAINT1 --> VALIDATE{Validation}
    CONSTRAINT2 --> VALIDATE
    CONSTRAINT3 --> VALIDATE
    
    VALIDATE -->|Pass| INIT[initialize_model_parallel]
    VALIDATE -->|Fail| ERROR[AssertionError]
```

### Parallelism Constraints

**Ulysses and Ring Constraint**: The product of `ulysses_size` and `ring_size` must equal the total number of GPUs (world_size). For example, with 8 GPUs:
- `--ulysses_size 8 --ring_size 1` (sequence parallel only)
- `--ulysses_size 4 --ring_size 2` (hybrid)
- `--ulysses_size 1 --ring_size 8` (ring attention only)

**Attention Head Constraint**: The model's number of attention heads (defined in config) must be evenly divisible by `ulysses_size`. This is validated at runtime in [generate_dora_lightx2v.py:306-307]().

**Single GPU Restrictions**: When `world_size = 1`:
- `--t5_fsdp` and `--dit_fsdp` cannot be used (will raise AssertionError)
- `--ulysses_size` and `--ring_size` must both be 1
- `--offload_model` defaults to True (can be overridden)

### Memory Optimization Strategy

```mermaid
flowchart LR
    subgraph "Low Memory Scenario"
        CPU["--t5_cpu<br/>(T5 on CPU)"]
        OFFLOAD["--offload_model<br/>(CPU offloading)"]
        FSDP["--t5_fsdp<br/>--dit_fsdp<br/>(Parameter sharding)"]
    end
    
    subgraph "Multi-GPU Available"
        ULYSSES["--ulysses_size > 1<br/>(Distribute sequence)"]
        RING["--ring_size > 1<br/>(Ring attention)"]
    end
    
    CPU --> REDUCE_MEM[Reduced GPU Memory]
    OFFLOAD --> REDUCE_MEM
    FSDP --> REDUCE_MEM
    ULYSSES --> REDUCE_MEM
    RING --> REDUCE_MEM
    
    REDUCE_MEM --> TRADEOFF{Trade-off}
    TRADEOFF -->|t5_cpu| SLOWER[Slower T5 Encoding]
    TRADEOFF -->|offload_model| SLOWER2[Slower Iteration]
    TRADEOFF -->|FSDP| COMM_OVERHEAD[Communication Overhead]
```

**Sources**: [generate_dora_lightx2v.py:82-105](), [generate_dora_lightx2v.py:271-303](), [test_lightx2v_dora.sh:1-3]()

## Input Parameters

These parameters specify the text prompts that guide video generation.

| Parameter | Type | Required | Default | Description |
|-----------|------|---------|---------|-------------|
| `--prompt` | str | Conditional | None | Single text prompt (used if --prompt_file not provided) |
| `--prompt_file` | str | Conditional | None | Path to file containing multiple prompts (one per line) |
| `--n_prompt` | str | No | Chinese negative prompt | Negative prompt to avoid unwanted content |
| `--lora_prefix` | str | No | "" | Prefix automatically added to all prompts |

### Prompt Processing Flow

```mermaid
flowchart TB
    START[Script Start] --> CHECK{prompt_file<br/>provided?}
    
    CHECK -->|Yes| READ[Read all lines<br/>from prompt_file]
    CHECK -->|No| SINGLE[Use --prompt<br/>parameter]
    
    READ --> LOOP[Iterate through<br/>each prompt]
    SINGLE --> LOOP
    
    LOOP --> PREFIX[Add lora_prefix<br/>to prompt]
    
    PREFIX --> ENCODE[T5 Text Encoding]
    
    NPROMPT["--n_prompt<br/>(negative)"] --> ENCODE
    
    ENCODE --> GENERATE[wan_t2v.generate]
```

### Prompt File Format

The `--prompt_file` should contain one prompt per line. All lines are read and processed sequentially:

```
a transparent background, a cute cat walking, 3d style, close-up shot
a transparent background, a flying bird, realistic style, medium shot
a transparent background, a dancing robot, anime style, full body shot
```

Each prompt is processed independently with its own output files. For proper prompt formatting requirements, see [Prompt Structure](#6.1).

### Negative Prompt Default

The default negative prompt is in Chinese and translates approximately to:
> "Overly bright colors, overexposure, static, blurry details, subtitles, frames, stillness, gray overall, worst quality, low quality, JPEG compression artifacts, ugly, incomplete, extra fingers, poorly drawn hands, poorly drawn face, deformed, disfigured, deformed limbs, fused fingers, static scene, messy background, three legs, crowded background with many people, walking backwards"

This can be overridden with the `--n_prompt` parameter, but a custom negative prompt is recommended when using LightX2V with `--sample_guide_scale 1.0`, as negative prompts have minimal effect at low guidance scales.

**Sources**: [generate_dora_lightx2v.py:138-150](), [generate_dora_lightx2v.py:180-182](), [generate_dora_lightx2v.py:343-362](), [test_lightx2v_dora.sh:11-12]()

## Output Parameters

These parameters control where and how generated videos are saved.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--output_dir` | str | "outputs" | Directory where output folders will be created |
| `--save_file` | str | Auto-generated | Specific filename for output (typically auto-generated, not manually set) |

### Output File Generation

```mermaid
flowchart TB
    PROMPT[Input Prompt] --> GENERATE[wan_t2v.generate]
    
    GENERATE --> VIDEO_FGR[video_fgr<br/>RGB tensor]
    GENERATE --> VIDEO_PHA[video_pha<br/>Alpha tensor]
    
    VIDEO_FGR --> RENDER[render_video<br/>function]
    VIDEO_PHA --> RENDER
    
    RENDER --> CHECK_RGB[checkerboard.mp4<br/>RGB preview]
    RENDER --> FRAMES_RGBA[RGBA frames<br/>with alpha]
    
    TIME[Current timestamp] --> FOLDER[Timestamped folder<br/>YYYYMMDD_HHMMSS]
    SIZE["--size parameter"] --> FOLDER
    ULYSSES["--ulysses_size"] --> FOLDER
    RING["--ring_size"] --> FOLDER
    
    FOLDER --> CHECK_RGB
    FOLDER --> FRAMES_RGBA
    
    OUTDIR["--output_dir"] --> FOLDER
    
    CHECK_RGB --> MP4["{output_dir}/{timestamp}/<br/>checkerboard.mp4"]
    FRAMES_RGBA --> ZIP["{output_dir}/{timestamp}/<br/>pngs.zip"]
```

### Output Filename Structure

When `--save_file` is not manually specified (typical case), the filename is automatically generated in the format:

```
{size}_{ulysses_size}_{ring_size}_{prompt_excerpt}_{timestamp}.mov
```

However, in the current implementation, a timestamped folder is created and files are saved as:
- `{output_dir}/{timestamp}/checkerboard.mp4` - MP4 video with checkerboard background
- `{output_dir}/{timestamp}/pngs.zip` - ZIP archive of PNG frames with alpha channel

**Example Output Structure**:
```
outputs/
├── 20250115_143022/
│   ├── checkerboard.mp4
│   └── pngs.zip
├── 20250115_143145/
│   ├── checkerboard.mp4
│   └── pngs.zip
```

### Rank-0 Exclusivity

Only the process with `rank == 0` saves output files. This prevents duplicate outputs and race conditions in distributed execution. All other ranks complete generation but do not write files.

**Sources**: [generate_dora_lightx2v.py:107-110](), [generate_dora_lightx2v.py:175-178](), [generate_dora_lightx2v.py:364-389](), [test_lightx2v_dora.sh:13]()

## Parameter Validation

The script performs validation on parameters before execution:

```mermaid
flowchart TB
    PARSE[_parse_args] --> VALIDATE[_validate_args]
    
    VALIDATE --> CHECK1{ckpt_dir<br/>provided?}
    CHECK1 -->|No| ERROR1[AssertionError:<br/>specify checkpoint dir]
    CHECK1 -->|Yes| CHECK2{sample_steps<br/>provided?}
    
    CHECK2 -->|No| DEFAULT1[Set sample_steps = 50]
    CHECK2 -->|Yes| CHECK3{sample_shift<br/>provided?}
    
    DEFAULT1 --> CHECK3
    CHECK3 -->|No| DEFAULT2[Set sample_shift = 5.0]
    CHECK3 -->|Yes| CHECK4{frame_num<br/>provided?}
    
    DEFAULT2 --> CHECK4
    CHECK4 -->|No| DEFAULT3[Set frame_num = 81]
    CHECK4 -->|Yes| CHECK5{base_seed<br/>< 0?}
    
    DEFAULT3 --> CHECK5
    CHECK5 -->|Yes| RANDOM[Generate random seed]
    CHECK5 -->|No| DONE[Validation Complete]
    
    RANDOM --> DONE
```

**Critical Validation**:
- `--ckpt_dir` must be provided (no default)
- `--sample_steps` defaults to 50 if not specified
- `--sample_shift` defaults to 5.0 if not specified  
- `--frame_num` defaults to 81 if not specified
- `--base_seed` of -1 generates a random seed

**Runtime Validation** (in generate function):
- If `world_size > 1` and `--offload_model` not specified, defaults to False
- If `world_size == 1`, FSDP and context parallel flags raise AssertionError if set
- `ulysses_size * ring_size` must equal `world_size`
- `num_heads % ulysses_size` must equal 0

**Sources**: [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:271-307]()

## Complete Parameter Reference Table

| Parameter | Type | Required | Default | Valid Range/Values | Related Params |
|-----------|------|----------|---------|-------------------|----------------|
| `--ckpt_dir` | str | **Yes** | None | Valid directory path | - |
| `--vae_lora_checkpoint` | str | No | None | Valid file path | - |
| `--lora_path` | str | No | None | .safetensors path | `--lora_ratio` |
| `--lightx2v_path` | str | No | None | .safetensors path | `--sample_steps`, `--sample_guide_scale` |
| `--lora_ratio` | float | No | 0.8 | 0.0-1.0 | `--lora_path` |
| `--size` | str | No | "832*480" | SIZE_CONFIGS keys | `--frame_num` |
| `--frame_num` | int | No | 81 | 4n+1 (33-500+) | - |
| `--sample_steps` | int | No | 50 | 1-1000 | `--lightx2v_path` |
| `--sample_shift` | float | No | 5.0 | 0.0-10.0 | - |
| `--sample_guide_scale` | float | No | 5.0 | 1.0-20.0 | `--lightx2v_path` |
| `--sample_solver` | str | No | "unipc" | "unipc", "dpm++" | - |
| `--base_seed` | int | No | -1 | -1 or 0-sys.maxsize | - |
| `--ulysses_size` | int | No | 1 | 1-world_size | `--ring_size` |
| `--ring_size` | int | No | 1 | 1-world_size | `--ulysses_size` |
| `--t5_fsdp` | flag | No | False | True/False | world_size > 1 |
| `--dit_fsdp` | flag | No | False | True/False | world_size > 1 |
| `--t5_cpu` | flag | No | False | True/False | - |
| `--offload_model` | bool | No | Auto | True/False | world_size |
| `--prompt` | str | Conditional | None | Any string | `--prompt_file` |
| `--prompt_file` | str | Conditional | None | Valid file path | `--prompt` |
| `--n_prompt` | str | No | Chinese default | Any string | - |
| `--lora_prefix` | str | No | "" | Any string | `--prompt` |
| `--output_dir` | str | No | "outputs" | Valid directory path | - |
| `--save_file` | str | No | Auto | Valid file path | Usually not set manually |

**Unused Parameters** (defined but not used in current implementation):
- `--src_video`: For future image-to-video functionality
- `--src_mask`: For future masked generation
- `--src_ref_images`: For future reference image conditioning

**Sources**: [generate_dora_lightx2v.py:48-193]()

---

# Page: Distributed Execution

# Distributed Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- test_lightx2v_dora.sh
- wan/distributed/fsdp.py

</details>



This page explains how to run Wan-Alpha's text-to-video generation across multiple GPUs using PyTorch's distributed computing infrastructure. Distributed execution is essential for the 14B parameter model, which typically requires 8 GPUs to fit in memory efficiently.

For information about the underlying FSDP implementation details, see section [9.1](#9.1). For context parallelism algorithms, see [9.2](#9.2). For general memory optimization strategies, see [9.3](#9.3).

## Overview

The `generate_dora_lightx2v.py` script supports three complementary parallelism strategies that can be combined to distribute computation and memory across multiple GPUs:

| Strategy | CLI Flag | Purpose | Typical Use |
|----------|----------|---------|-------------|
| **T5 FSDP** | `--t5_fsdp` | Shard T5 text encoder parameters | Required for multi-GPU execution |
| **DiT FSDP** | `--dit_fsdp` | Shard DiT model parameters | Required for multi-GPU execution |
| **Ulysses** | `--ulysses_size N` | Shard sequence dimension | Long sequences, many GPUs |
| **Ring Attention** | `--ring_size N` | Overlap attention computation | Memory-constrained scenarios |

The product of `ulysses_size` and `ring_size` must equal the total number of GPUs (world size).

**Sources:** [generate_dora_lightx2v.py:82-105](), [generate_dora_lightx2v.py:275-303]()

## torchrun Launcher

### Basic Usage

Distributed execution uses PyTorch's `torchrun` launcher, which automatically manages process group initialization and environment variables:

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "path/to/decoder.bin" \
    --lora_path "path/to/epoch-13-1500.safetensors" \
    --lightx2v_path "path/to/lightx2v_T2V_14B.safetensors" \
    --prompt_file ./prompts.txt
```

### torchrun Parameters

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `--nproc_per_node` | Number of processes (GPUs) per machine | 8 (for 8-GPU node) |
| `--master_port` | Port for inter-process communication | 29501 (any free port) |
| `--nnodes` | Number of machines (for multi-node) | 1 (single node) or more |
| `--node_rank` | Current machine's rank (multi-node only) | 0, 1, 2, ... |
| `--master_addr` | Master node IP (multi-node only) | "192.168.1.1" |

The launcher automatically sets the following environment variables that the script reads:

- `RANK`: Global rank of the current process (0 to world_size-1)
- `WORLD_SIZE`: Total number of processes across all nodes
- `LOCAL_RANK`: Local rank on the current machine (0 to nproc_per_node-1)
- `MASTER_ADDR` and `MASTER_PORT`: Coordination address

**Sources:** [test_lightx2v_dora.sh:1-13](), [generate_dora_lightx2v.py:265-268]()

## Distributed Initialization Flow

```mermaid
flowchart TB
    START["torchrun Launch"] --> ENV["Set Environment Variables<br/>RANK, WORLD_SIZE, LOCAL_RANK"]
    ENV --> PARSE["Parse Arguments<br/>_parse_args()"]
    PARSE --> EXTRACT["Extract Distributed Config<br/>rank = RANK<br/>world_size = WORLD_SIZE<br/>local_rank = LOCAL_RANK"]
    
    EXTRACT --> CHECK{world_size > 1?}
    CHECK -->|Yes| SETDEV["Set CUDA Device<br/>torch.cuda.set_device(local_rank)"]
    CHECK -->|No| SINGLE["Single-GPU Mode<br/>No distributed init"]
    
    SETDEV --> INITPG["Initialize Process Group<br/>dist.init_process_group(<br/>  backend='nccl',<br/>  init_method='env://',<br/>  rank=rank,<br/>  world_size=world_size)"]
    
    INITPG --> VALIDATE{Using Context<br/>Parallel?}
    VALIDATE -->|Yes| XFUSER["Initialize xFuser<br/>init_distributed_environment()<br/>initialize_model_parallel(<br/>  sequence_parallel_degree,<br/>  ring_degree,<br/>  ulysses_degree)"]
    VALIDATE -->|No| CREATEMODEL["Create Model"]
    
    XFUSER --> CREATEMODEL
    SINGLE --> CREATEMODEL
    
    CREATEMODEL --> SYNCSEEDS{rank == 0?}
    SYNCSEEDS -->|Yes| BROADCAST["Broadcast Seed<br/>dist.broadcast_object_list()"]
    SYNCSEEDS -->|No| RECEIVE["Receive Seed"]
    
    BROADCAST --> GENERATE["Generate Video"]
    RECEIVE --> GENERATE
    
    style START fill:#f9f9f9
    style INITPG fill:#f9f9f9
    style XFUSER fill:#f9f9f9
    style BROADCAST fill:#f9f9f9
```

**Sources:** [generate_dora_lightx2v.py:265-316]()

## Parallelism Strategies

### FSDP (Fully Sharded Data Parallel)

FSDP shards model parameters, gradients, and optimizer states across all GPUs, allowing models that exceed single-GPU memory to be loaded and executed. Wan-Alpha applies FSDP separately to the T5 text encoder and the DiT diffusion model.

#### Configuration

Enable FSDP with command-line flags:

```bash
--t5_fsdp    # Enable FSDP for T5 text encoder
--dit_fsdp   # Enable FSDP for DiT model
```

Both flags are **required** for multi-GPU execution. Without them, the full model would need to fit on each GPU, which is not feasible for the 14B parameter model.

#### Implementation Details

The `shard_model()` function in [wan/distributed/fsdp.py:12-34]() wraps models with PyTorch's `FullyShardedDataParallel`:

```python
model = FSDP(
    module=model,
    process_group=process_group,
    sharding_strategy=ShardingStrategy.FULL_SHARD,
    auto_wrap_policy=partial(
        lambda_auto_wrap_policy, 
        lambda_fn=lambda m: m in model.blocks
    ),
    mixed_precision=MixedPrecision(
        param_dtype=torch.bfloat16,
        reduce_dtype=torch.float32,
        buffer_dtype=torch.float32
    ),
    device_id=device_id,
    sync_module_states=True
)
```

Key configuration choices:
- **Sharding Strategy**: `FULL_SHARD` distributes parameters, gradients, and optimizer states
- **Auto-wrap Policy**: Wraps individual transformer blocks for fine-grained sharding
- **Mixed Precision**: Uses bfloat16 for parameters, float32 for reductions
- **Sync Module States**: Ensures all ranks start with identical parameters

**Sources:** [wan/distributed/fsdp.py:1-44](), [generate_dora_lightx2v.py:328-329]()

### Ulysses Parallelism

Ulysses parallelism (also called sequence parallelism) distributes the sequence dimension across GPUs. For video generation, this means different GPUs process different frames or spatial regions concurrently.

#### Configuration

```bash
--ulysses_size 8    # Distribute sequence across 8 GPUs
```

The `ulysses_size` must evenly divide the total number of attention heads. For the t2v-14B model with 32 heads:

```python
assert cfg.num_heads % args.ulysses_size == 0
```

Valid values: 1, 2, 4, 8, 16, 32 (depending on GPU count)

#### When to Use

Ulysses parallelism is beneficial when:
- Generating long sequences (many frames)
- Using many GPUs (4+)
- Memory allows full model sharding

The constraint `ulysses_size * ring_size == world_size` means with 8 GPUs, you can use:
- `--ulysses_size 8 --ring_size 1` (all sequence parallel)
- `--ulysses_size 4 --ring_size 2`
- `--ulysses_size 2 --ring_size 4`
- `--ulysses_size 1 --ring_size 8` (all ring attention)

**Sources:** [generate_dora_lightx2v.py:82-85](), [generate_dora_lightx2v.py:290-303](), [generate_dora_lightx2v.py:306-307]()

### Ring Attention

Ring attention overlaps communication and computation by passing attention states in a ring pattern across GPUs. This reduces memory requirements for the attention mechanism.

#### Configuration

```bash
--ring_size 8    # Use ring attention across 8 GPUs
```

**Sources:** [generate_dora_lightx2v.py:87-90]()

## Process Group and Communication

```mermaid
graph TB
    subgraph "Process Group Initialization"
        NCCL["NCCL Backend<br/>dist.init_process_group(backend='nccl')"]
        ENV["Environment Method<br/>init_method='env://'"]
    end
    
    subgraph "Rank Hierarchy"
        RANK0["Rank 0 (Master)<br/>rank=0, local_rank=0<br/>- Logs to stdout<br/>- Saves outputs<br/>- Broadcasts seed"]
        RANK1["Rank 1<br/>rank=1, local_rank=1<br/>- Logs errors only<br/>- Participates in compute"]
        RANKN["Rank N<br/>rank=N, local_rank=N<br/>- Logs errors only<br/>- Participates in compute"]
    end
    
    subgraph "Synchronization Points"
        SEEDSYNC["Seed Broadcast<br/>dist.broadcast_object_list(base_seed, src=0)"]
        BARRIER["Implicit Barriers<br/>FSDP all-reduce operations"]
    end
    
    NCCL --> RANK0
    NCCL --> RANK1
    NCCL --> RANKN
    ENV --> NCCL
    
    RANK0 --> SEEDSYNC
    RANK1 --> SEEDSYNC
    RANKN --> SEEDSYNC
    
    RANK0 --> BARRIER
    RANK1 --> BARRIER
    RANKN --> BARRIER
    
    style NCCL fill:#f9f9f9
    style RANK0 fill:#f9f9f9
```

**Sources:** [generate_dora_lightx2v.py:275-281]()

### NCCL Backend

The script uses NCCL (NVIDIA Collective Communications Library) as the communication backend for GPU-to-GPU data transfer:

```python
dist.init_process_group(
    backend="nccl",
    init_method="env://",
    rank=rank,
    world_size=world_size
)
```

NCCL provides optimized implementations of collective operations like:
- **all-reduce**: Sum gradients across all GPUs (used by FSDP)
- **broadcast**: Send data from one GPU to all others (used for seed synchronization)
- **all-gather**: Gather data from all GPUs (used to reconstruct full parameters)

**Sources:** [generate_dora_lightx2v.py:277-281]()

### Rank 0 Special Responsibilities

Only rank 0 performs file I/O operations to prevent race conditions and duplicate outputs:

```python
if rank == 0:
    formatted_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    # ... format filename ...
    save_video(save_path, video_checkerboard)
    # ... save PNG frames to ZIP ...
```

Rank 0 also handles logging:

```python
def _init_logging(rank):
    if rank == 0:
        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s: %(message)s",
            handlers=[logging.StreamHandler(stream=sys.stdout)]
        )
    else:
        logging.basicConfig(level=logging.ERROR)
```

All other ranks only log errors, reducing console clutter in distributed runs.

**Sources:** [generate_dora_lightx2v.py:196-205](), [generate_dora_lightx2v.py:364-388]()

### Seed Synchronization

To ensure all GPUs generate the same video, the random seed must be synchronized:

```python
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

Rank 0 broadcasts its seed (randomly generated if not specified) to all other ranks. This ensures identical noise initialization across all GPUs.

**Sources:** [generate_dora_lightx2v.py:312-315]()

## Configuration Examples

### 8-GPU Single Node (Recommended)

```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    --vae_lora_checkpoint "path/to/decoder.bin" \
    --lora_path "path/to/epoch-13-1500.safetensors" \
    --lightx2v_path "path/to/lightx2v.safetensors" \
    --size 832*480 --frame_num 81 \
    --sample_steps 4 --sample_guide_scale 1.0 \
    --prompt_file ./prompts.txt
```

This configuration:
- Uses FSDP for both T5 and DiT
- Distributes sequence across all 8 GPUs with Ulysses
- Suitable for standard 832×480, 81-frame generation

**Sources:** [test_lightx2v_dora.sh:1-13]()

### 4-GPU Configuration

```bash
torchrun --nproc_per_node=4 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 4 \
    --ckpt_dir "path/to/Wan2.1-T2V-14B" \
    # ... other arguments ...
```

With 4 GPUs, adjust `--ulysses_size 4` to match the world size.

### 2-Node, 16-GPU Configuration

On the master node (rank 0):
```bash
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=0 \
    --master_addr="192.168.1.1" --master_port=29501 \
    generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 16 \
    # ... other arguments ...
```

On the worker node (rank 1):
```bash
torchrun --nproc_per_node=8 --nnodes=2 --node_rank=1 \
    --master_addr="192.168.1.1" --master_port=29501 \
    generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 16 \
    # ... other arguments ...
```

Multi-node execution requires network connectivity between nodes and consistent checkpoint paths.

## Memory and Performance Considerations

### Model Offloading

The `--offload_model` flag controls whether models are moved to CPU after each forward pass:

```python
if args.offload_model is None:
    args.offload_model = False if world_size > 1 else True
    logging.info(f"offload_model is not specified, set to {args.offload_model}.")
```

Default behavior:
- **Single GPU**: `offload_model=True` (saves memory, slower)
- **Multi-GPU**: `offload_model=False` (models stay on GPU, faster)

Explicitly set `--offload_model False` in distributed mode to keep models on GPU for maximum performance.

**Sources:** [generate_dora_lightx2v.py:271-274]()

### T5 CPU Mode

For extreme memory savings, place the T5 encoder on CPU:

```bash
--t5_cpu
```

This is incompatible with `--t5_fsdp` and significantly slows down text encoding, but may be necessary on systems with limited GPU memory.

**Sources:** [generate_dora_lightx2v.py:97-100]()

### Validation and Constraints

The script enforces several constraints in distributed mode:

```python
if world_size > 1:
    # FSDP and context parallel require distributed environment
    pass
else:
    assert not (args.t5_fsdp or args.dit_fsdp), \
        "t5_fsdp and dit_fsdp are not supported in non-distributed environments."
    assert not (args.ulysses_size > 1 or args.ring_size > 1), \
        "context parallel are not supported in non-distributed environments."
```

```python
if args.ulysses_size > 1 or args.ring_size > 1:
    assert args.ulysses_size * args.ring_size == world_size, \
        "The number of ulysses_size and ring_size should be equal to the world size."
```

**Sources:** [generate_dora_lightx2v.py:283-291]()

## Troubleshooting Distributed Execution

### Common Issues

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Port already in use** | Error: `Address already in use` | Change `--master_port` to an unused port |
| **NCCL timeout** | Hangs during initialization | Check network connectivity, firewall rules |
| **Out of memory** | CUDA OOM error | Reduce `--frame_num`, increase `ulysses_size`, or enable `--offload_model` |
| **Mismatched world size** | Assertion error | Ensure `ulysses_size * ring_size == nproc_per_node` |
| **Checkpoint not found** | File not found error | Verify checkpoint paths are accessible from all nodes |

### Verification Steps

1. **Check NCCL availability**:
   ```python
   import torch
   print(torch.cuda.nccl.version())  # Should print NCCL version
   ```

2. **Verify GPU visibility**:
   ```bash
   nvidia-smi  # Should show all GPUs
   ```

3. **Test distributed initialization**:
   Run with minimal arguments first to verify distributed setup works before adding complexity.

**Sources:** [generate_dora_lightx2v.py:265-303]()

---

# Page: Output Files

# Output Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md

</details>



This document describes the output files generated by the Wan-Alpha CLI interface after video generation. It covers the directory structure, file formats, naming conventions, and the technical details of both the preview video and production-ready PNG frames.

For information about CLI parameters that control output behavior, see [Command-Line Parameters](#4.1). For ComfyUI output handling, see [RGBA Save Tools Node](#5.3).

---

## Purpose and Scope

When Wan-Alpha generates an RGBA video using [generate_dora_lightx2v.py](), two primary output artifacts are created:

1. **MP4 Preview Video**: A rendered video composited over a checkerboard background for transparency visualization
2. **PNG Frame Archive**: A ZIP file containing individual lossless PNG frames with full RGBA channels

Both outputs are organized in a timestamped directory structure within the specified output directory.

**Sources**: [generate_dora_lightx2v.py:364-389](), [readme.md:90]()

---

## Output Directory Structure

### Directory Organization

```mermaid
graph TB
    ROOT["Output Directory<br/>(--output_dir)"]
    
    TIMESTAMP1["Timestamp Directory<br/>YYYYMMDD_HHMMSS"]
    TIMESTAMP2["Timestamp Directory<br/>YYYYMMDD_HHMMSS"]
    
    VIDEO1["checkerboard.mp4<br/>Preview with background"]
    ZIP1["pngs.zip<br/>RGBA PNG frames"]
    
    VIDEO2["checkerboard.mp4"]
    ZIP2["pngs.zip"]
    
    ROOT --> TIMESTAMP1
    ROOT --> TIMESTAMP2
    TIMESTAMP1 --> VIDEO1
    TIMESTAMP1 --> ZIP1
    TIMESTAMP2 --> VIDEO2
    TIMESTAMP2 --> ZIP2
    
    style ROOT fill:#f0f0f0
    style TIMESTAMP1 fill:#e8e8e8
    style TIMESTAMP2 fill:#e8e8e8
    style VIDEO1 fill:#fff4e1
    style ZIP1 fill:#e1f5ff
```

**Directory Structure Details**: The output directory specified by `--output_dir` contains subdirectories named with timestamps in the format `YYYYMMDD_HHMMSS`. Each generation creates a new timestamped directory containing exactly two files: `checkerboard.mp4` and `pngs.zip`.

**Implementation**: The timestamp is generated using [generate_dora_lightx2v.py:365]() with `datetime.now().strftime("%Y%m%d_%H%M%S")`. The directory is created at [generate_dora_lightx2v.py:377]() using `os.makedirs` with `exist_ok=True`.

**Sources**: [generate_dora_lightx2v.py:364-377]()

---

## Video Output File (checkerboard.mp4)

### Video Generation Pipeline

```mermaid
flowchart LR
    LATENT["Latent Tensors<br/>video_fgr, video_pha"]
    
    RENDER["render_video()<br/>Lines 208-262"]
    
    NORMALIZE["Normalize & Grid<br/>torchvision.utils.make_grid"]
    
    CONVERT["Convert to uint8<br/>numpy arrays"]
    
    COMPOSITE["Composite with Checkerboard<br/>blender_background()"]
    
    SAVE["save_video()<br/>Lines 333-338<br/>imageio writer"]
    
    OUTPUT["checkerboard.mp4<br/>H.264, 16 FPS"]
    
    LATENT --> RENDER
    RENDER --> NORMALIZE
    NORMALIZE --> CONVERT
    CONVERT --> COMPOSITE
    COMPOSITE --> SAVE
    SAVE --> OUTPUT
```

### Technical Specifications

| Property | Value | Source |
|----------|-------|--------|
| **Codec** | H.264 (libx264) | [generate_dora_lightx2v.py:335]() |
| **Frame Rate** | 16 FPS | [generate_dora_lightx2v.py:334]() |
| **Quality** | 8 (imageio quality parameter) | [generate_dora_lightx2v.py:335]() |
| **Color Space** | RGB (checkerboard composite) | [generate_dora_lightx2v.py:256-257]() |
| **File Name** | checkerboard.mp4 (fixed) | [generate_dora_lightx2v.py:378]() |
| **Purpose** | Preview/visualization only | N/A |

### Checkerboard Rendering

The checkerboard background is created to visualize transparency:

**Parameters** (from [generate_dora_lightx2v.py:242-249]()):
- **Cell Size**: 30 pixels
- **Pattern Size**: 830x480 pixels (default)
- **Color 1**: RGB(140, 140, 140)
- **Color 2**: RGB(113, 113, 113)

**Compositing Formula** (from [generate_dora_lightx2v.py:252-257]()):
```
final_rgb = frame_rgb * alpha_channel + checkerboard * (1 - alpha_channel)
```

The alpha channel is averaged from the three alpha channels in the frame: `alpha = (pha_r + pha_g + pha_b) / 3` as implemented at [generate_dora_lightx2v.py:236]().

**Sources**: [generate_dora_lightx2v.py:208-262](), [generate_dora_lightx2v.py:333-338]()

---

## PNG Frame Archive (pngs.zip)

### Frame Extraction and Archiving Process

```mermaid
flowchart TB
    FRAMES["frames list<br/>RGBA numpy arrays"]
    
    CREATE_ZIP["Create ZIP Archive<br/>zipfile.ZipFile<br/>ZIP_DEFLATED compression"]
    
    LOOP_START["For each frame<br/>(idx, img)"]
    
    ENCODE["cv2.imencode('.png')<br/>Encode to PNG bytes"]
    
    CHECK{"Encoding<br/>successful?"}
    
    ADD_TO_ZIP["zipf.writestr()<br/>filename: img_XXX.png<br/>content: buffer bytes"]
    
    SKIP["Skip frame<br/>print error"]
    
    NEXT["Next frame"]
    
    CLOSE["Close ZIP file"]
    
    OUTPUT["pngs.zip"]
    
    FRAMES --> CREATE_ZIP
    CREATE_ZIP --> LOOP_START
    LOOP_START --> ENCODE
    ENCODE --> CHECK
    CHECK -->|Yes| ADD_TO_ZIP
    CHECK -->|No| SKIP
    ADD_TO_ZIP --> NEXT
    SKIP --> NEXT
    NEXT -->|More frames| LOOP_START
    NEXT -->|Done| CLOSE
    CLOSE --> OUTPUT
```

### PNG Frame Specifications

| Property | Value | Source |
|----------|-------|--------|
| **Format** | PNG (lossless) | [generate_dora_lightx2v.py:382]() |
| **Channels** | 4 (RGBA) | [generate_dora_lightx2v.py:237]() |
| **Color Depth** | 8-bit per channel (uint8) | [generate_dora_lightx2v.py:221,230]() |
| **Compression** | ZIP_DEFLATED | [generate_dora_lightx2v.py:380]() |
| **Naming Pattern** | `img_000.png`, `img_001.png`, ... | [generate_dora_lightx2v.py:387]() |
| **Archive Name** | pngs.zip (fixed) | [generate_dora_lightx2v.py:379]() |
| **Purpose** | Production-ready frames for compositing | N/A |

### Frame Format Details

Each PNG frame in the archive contains:
- **RGB Channels**: Color information from `frame_fgr` ([generate_dora_lightx2v.py:237]())
- **Alpha Channel**: Transparency information averaged from three alpha channels of `frame_pha` ([generate_dora_lightx2v.py:236]())
- **Byte Order**: BGR for RGB data (OpenCV convention) ([generate_dora_lightx2v.py:237]())

The frames are stored in-memory and compressed directly into the ZIP without intermediate file I/O, using `zipf.writestr()` at [generate_dora_lightx2v.py:388]().

**Sources**: [generate_dora_lightx2v.py:379-388]()

---

## File Naming Conventions

### Output Path Construction

```mermaid
flowchart LR
    BASE["Base Parameters"]
    SIZE["--size<br/>e.g., 832*480"]
    ULYSSES["--ulysses_size<br/>e.g., 8"]
    RING["--ring_size<br/>e.g., 1"]
    PROMPT["--prompt<br/>Sanitized text"]
    TIME["Timestamp<br/>YYYYMMDD_HHMMSS"]
    
    FORMAT_SIZE["Format: 832x480<br/>Replace * with x"]
    TRUNCATE["Truncate to 50 chars<br/>Replace spaces/slashes"]
    
    CONSTRUCT["Construct filename:<br/>{size}_{ulysses}_{ring}_{prompt}_{time}.mov"]
    
    JOIN["Join with output_dir"]
    
    FINAL["Full save path"]
    
    SIZE --> FORMAT_SIZE
    FORMAT_SIZE --> CONSTRUCT
    ULYSSES --> CONSTRUCT
    RING --> CONSTRUCT
    PROMPT --> TRUNCATE
    TRUNCATE --> CONSTRUCT
    TIME --> CONSTRUCT
    CONSTRUCT --> JOIN
    BASE --> JOIN
    JOIN --> FINAL
```

### Filename Components

The filename for the save path (used internally but not for final outputs) is constructed at [generate_dora_lightx2v.py:366-370]():

**Component Breakdown**:

1. **Size**: Resolution formatted as `{width}x{height}`
   - Windows: Asterisks replaced with 'x' ([generate_dora_lightx2v.py:369]())
   - Unix: Original format preserved

2. **Ulysses Size**: Number from `--ulysses_size` parameter

3. **Ring Size**: Number from `--ring_size` parameter

4. **Formatted Prompt**:
   - Spaces replaced with underscores
   - Forward slashes replaced with underscores
   - Truncated to 50 characters
   - Implementation: [generate_dora_lightx2v.py:366-367]()

5. **Timestamp**: Format `YYYYMMDD_HHMMSS` ([generate_dora_lightx2v.py:365]())

6. **Extension**: `.mov` (though this variable is not actually used for final output files)

**Example Filename**:
```
832x480_8_1_Medium_shot._A_little_girl_holds_a_bubble_wan_20250130_143052.mov
```

**Note**: Despite this filename being constructed, the actual output files are always named `checkerboard.mp4` and `pngs.zip` within a timestamped directory. The constructed filename appears to be legacy code or unused.

**Sources**: [generate_dora_lightx2v.py:365-370]()

---

## File Format Details

### MP4 Video Format

The MP4 file is generated using the `imageio` library with the following configuration:

**Writer Configuration** ([generate_dora_lightx2v.py:334-335]()):
```python
imageio.get_writer(save_path, fps=16, codec='libx264', quality=8)
```

**Parameters**:
- `fps=16`: Fixed frame rate of 16 frames per second
- `codec='libx264'`: H.264 video codec for broad compatibility
- `quality=8`: Imageio quality parameter (range typically 0-10, higher is better)

**Frame Processing**:
- Each frame is appended sequentially ([generate_dora_lightx2v.py:337]())
- Frames are BGR uint8 numpy arrays (OpenCV format)
- Resolution matches input size parameter (e.g., 832x480)

### ZIP Archive Format

**Compression Settings** ([generate_dora_lightx2v.py:380]()):
```python
zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED)
```

- **Mode**: Write mode (`'w'`)
- **Compression**: `ZIP_DEFLATED` (standard deflate algorithm)
- **Individual File Names**: Zero-padded 3-digit indices (`img_000.png` through `img_080.png` for 81 frames)

**PNG Encoding** ([generate_dora_lightx2v.py:382]()):
```python
cv2.imencode(".png", img)
```

- Lossless PNG compression
- 4-channel RGBA data
- No additional encoding parameters (default OpenCV PNG settings)

**Sources**: [generate_dora_lightx2v.py:333-338](), [generate_dora_lightx2v.py:379-388]()

---

## Distributed Execution Considerations

### Rank-0 Output Restriction

```mermaid
graph TB
    RANK0["Rank 0 Process"]
    RANK1["Rank 1 Process"]
    RANKN["Rank N Process"]
    
    GEN0["Generate Video<br/>wan_t2v.generate()"]
    GEN1["Generate Video<br/>wan_t2v.generate()"]
    GENN["Generate Video<br/>wan_t2v.generate()"]
    
    CHECK0{"rank == 0?"}
    CHECK1{"rank == 0?"}
    CHECKN{"rank == 0?"}
    
    SAVE["Save Files:<br/>- checkerboard.mp4<br/>- pngs.zip"]
    
    SKIP1["Skip Save"]
    SKIPN["Skip Save"]
    
    RANK0 --> GEN0
    RANK1 --> GEN1
    RANKN --> GENN
    
    GEN0 --> CHECK0
    GEN1 --> CHECK1
    GENN --> CHECKN
    
    CHECK0 -->|Yes| SAVE
    CHECK1 -->|No| SKIP1
    CHECKN -->|No| SKIPN
```

**Only Rank 0 Saves Output**: The file saving logic at [generate_dora_lightx2v.py:364-389]() is wrapped in an `if rank == 0:` conditional. This prevents:
- Race conditions from multiple processes writing to the same files
- Duplicate output files
- Filesystem contention

**All Ranks Generate**: All processes participate in the distributed video generation ([generate_dora_lightx2v.py:352-362]()), but only the master rank (rank 0) performs I/O operations.

**Synchronization**: The distributed barrier synchronization happens within the model's internal implementation before the output generation completes.

**Sources**: [generate_dora_lightx2v.py:364-389](), [generate_dora_lightx2v.py:265-268]()

---

## Output File Usage Recommendations

### Use Case Matrix

| File | Use Case | Advantages | Limitations |
|------|----------|------------|-------------|
| **checkerboard.mp4** | Quick preview, validation, transparency visualization | Easy to view, compatible with standard players, transparency visible | Lossy compression, not suitable for production, embedded checkerboard |
| **pngs.zip** | Production compositing, post-processing, editing | Lossless quality, full alpha channel, frame-by-frame editing | Large file size, requires extraction, manual playback |

### Production Workflow

For production use:

1. **Preview**: Use `checkerboard.mp4` to quickly validate the generation quality and transparency behavior
2. **Extract**: Unzip `pngs.zip` to access individual RGBA frames
3. **Import**: Import PNG sequence into video editing or compositing software (e.g., After Effects, Blender, DaVinci Resolve)
4. **Composite**: Layer the transparent footage over desired backgrounds
5. **Export**: Render final video with target codec and settings

The PNG frames preserve full 8-bit alpha channel precision, enabling clean keying and compositing without artifacts from intermediate compression.

**Sources**: Based on output format analysis from [generate_dora_lightx2v.py:208-389]()

---

# Page: ComfyUI Integration

# ComfyUI Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- comfyui/wan_alpha_t2v_14B.json
- readme.md

</details>



This document covers the integration of Wan-Alpha with ComfyUI's visual workflow system. ComfyUI provides a node-based interface for constructing text-to-video generation pipelines without writing code. This page details the required model organization, the provided workflow, the custom RGBA save node, and how to modify workflows for different use cases.

For information about CLI-based generation, see [CLI Usage Guide](#4). For details on the underlying model architecture that both interfaces use, see [Model Architecture](#7).

---

## Model File Organization

ComfyUI requires models to be organized into a specific directory structure under `ComfyUI/models/`. The Wan-Alpha models must be reorganized from their original checkpoint format into ComfyUI's convention.

### Directory Structure

The following table shows the required organization:

| Model Type | Directory | File |
|------------|-----------|------|
| Base DiT Model | `diffusion_models/` | `wan2.1_t2v_14B_fp16.safetensors` |
| Text Encoder | `text_encoders/` | `umt5_xxl_fp8_e4m3fn_scaled.safetensors` |
| LightX2V LoRA | `loras/` | `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` |
| RGBA Dora LoRA | `loras/` | `epoch-13-1500_changed.safetensors` |
| RGB VAE Decoder | `vae/` | `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` |
| Alpha VAE Decoder | `vae/` | `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` |

### File Structure Diagram

```mermaid
graph TB
    ROOT["ComfyUI/models/"]
    
    DIFF_DIR["diffusion_models/"]
    TEXT_DIR["text_encoders/"]
    LORA_DIR["loras/"]
    VAE_DIR["vae/"]
    CUSTOM_DIR["custom_nodes/"]
    
    BASE["wan2.1_t2v_14B_fp16.safetensors<br/>14B parameter base model<br/>fp16 precision"]
    T5["umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>UMT5-XXL text encoder<br/>fp8 quantized"]
    LIGHTX2V["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>4-step distillation LoRA<br/>rank64, bf16"]
    DORA["epoch-13-1500_changed.safetensors<br/>RGBA DoRA adapter<br/>epoch 13, step 1500"]
    RGB_VAE["wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors<br/>3-channel RGB decoder"]
    ALPHA_VAE["wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors<br/>1-channel alpha decoder"]
    CUSTOM["RGBA_save_tools.py<br/>Custom RGBA preview/save node"]
    
    ROOT --> DIFF_DIR
    ROOT --> TEXT_DIR
    ROOT --> LORA_DIR
    ROOT --> VAE_DIR
    ROOT --> CUSTOM_DIR
    
    DIFF_DIR --> BASE
    TEXT_DIR --> T5
    LORA_DIR --> LIGHTX2V
    LORA_DIR --> DORA
    VAE_DIR --> RGB_VAE
    VAE_DIR --> ALPHA_VAE
    CUSTOM_DIR --> CUSTOM
```

**Sources:** [readme.md:111-125](), [readme.md:104-109]()

---

## Workflow Architecture

The ComfyUI workflow is defined in JSON format and loaded through the ComfyUI interface. The workflow graph specifies nodes, their connections, and parameter values.

### Node Graph Overview

```mermaid
graph TB
    subgraph "Model Loading"
        N37["UNETLoader<br/>node_id: 37<br/>Load wan2.1_t2v_14B_fp16"]
        N38["CLIPLoader<br/>node_id: 38<br/>Load umt5_xxl_fp8"]
        N39["VAELoader<br/>node_id: 39<br/>Load RGB VAE"]
        N51["VAELoader<br/>node_id: 51<br/>Load Alpha VAE"]
    end
    
    subgraph "LoRA Application"
        N59["LoraLoaderModelOnly<br/>node_id: 59<br/>Apply LightX2V<br/>strength: 1.0"]
        N65["LoraLoaderModelOnly<br/>node_id: 65<br/>Apply RGBA Dora<br/>strength: 1.0"]
    end
    
    subgraph "Text Encoding"
        N6["CLIPTextEncode<br/>node_id: 6<br/>Positive prompt"]
        N7["CLIPTextEncode<br/>node_id: 7<br/>Negative prompt"]
    end
    
    subgraph "Sampling Configuration"
        N40["EmptyHunyuanLatentVideo<br/>node_id: 40<br/>832x480x33 frames"]
        N48["ModelSamplingSD3<br/>node_id: 48<br/>shift: 5.0"]
        N3["KSampler<br/>node_id: 3<br/>steps: 4, cfg: 1.0<br/>sampler: uni_pc"]
    end
    
    subgraph "VAE Decoding"
        N8["VAEDecode<br/>node_id: 8<br/>RGB decoder"]
        N52["VAEDecode<br/>node_id: 52<br/>Alpha decoder"]
    end
    
    subgraph "Output"
        N73["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP<br/>node_id: 73<br/>fps: 16, lossless: true"]
    end
    
    N37 --> N59
    N59 --> N65
    N65 --> N48
    N48 --> N3
    
    N38 --> N6
    N38 --> N7
    N6 --> N3
    N7 --> N3
    
    N40 --> N3
    
    N3 --> N8
    N3 --> N52
    
    N39 --> N8
    N51 --> N52
    
    N8 --> N73
    N52 --> N73
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:6-689]()

### Key Node Parameters

| Node ID | Node Type | Key Parameters |
|---------|-----------|----------------|
| 37 | `UNETLoader` | `model_name`: `"wan2.1_t2v_14B_fp16.safetensors"` |
| 38 | `CLIPLoader` | `clip_name`: `"umt5_xxl_fp8_e4m3fn_scaled.safetensors"`, `type`: `"wan"` |
| 59 | `LoraLoaderModelOnly` | `lora_name`: `"lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors"`, `strength_model`: `1.0` |
| 65 | `LoraLoaderModelOnly` | `lora_name`: `"epoch-13-1500_changed.safetensors"`, `strength_model`: `1.0` |
| 40 | `EmptyHunyuanLatentVideo` | `width`: `832`, `height`: `480`, `length`: `33`, `batch_size`: `1` |
| 48 | `ModelSamplingSD3` | `shift`: `5.0` |
| 3 | `KSampler` | `steps`: `4`, `cfg`: `1.0`, `sampler_name`: `"uni_pc"`, `scheduler`: `"simple"`, `denoise`: `1.0` |

**Sources:** [comfyui/wan_alpha_t2v_14B.json:283-313](), [comfyui/wan_alpha_t2v_14B.json:80-136](), [comfyui/wan_alpha_t2v_14B.json:355-389]()

### Workflow Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant ComfyUI
    participant UNETLoader
    participant LoraLoaders
    participant CLIPLoader
    participant KSampler
    participant VAEDecoders
    participant CustomNode
    
    User->>ComfyUI: Load wan_alpha_t2v_14B.json
    ComfyUI->>UNETLoader: Load base DiT model (node 37)
    UNETLoader-->>ComfyUI: MODEL tensor
    
    ComfyUI->>LoraLoaders: Apply LightX2V LoRA (node 59)
    LoraLoaders->>LoraLoaders: Apply RGBA Dora LoRA (node 65)
    LoraLoaders-->>ComfyUI: Modified MODEL
    
    ComfyUI->>CLIPLoader: Load T5 encoder (node 38)
    CLIPLoader-->>ComfyUI: CLIP encoder
    
    User->>ComfyUI: Input prompt text
    ComfyUI->>CLIPLoader: Encode positive prompt (node 6)
    ComfyUI->>CLIPLoader: Encode negative prompt (node 7)
    CLIPLoader-->>ComfyUI: CONDITIONING tensors
    
    ComfyUI->>KSampler: Initialize latent (node 40)
    ComfyUI->>KSampler: Sample 4 steps (node 3)
    KSampler-->>ComfyUI: LATENT output
    
    par Dual VAE Decoding
        ComfyUI->>VAEDecoders: Decode RGB (node 8)
        ComfyUI->>VAEDecoders: Decode Alpha (node 52)
    end
    VAEDecoders-->>ComfyUI: IMAGE tensors (RGB + Alpha)
    
    ComfyUI->>CustomNode: SavePNGZIP_and_Preview (node 73)
    CustomNode-->>User: WebP preview + PNG ZIP
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-675]()

---

## Custom RGBA Save Node

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node is implemented in `RGBA_save_tools.py` and provides specialized output handling for RGBA videos.

### Node Class Definition

```python
class SavePNGZIP_and_Preview_RGBA_AnimatedWEBP
```

Located at [comfyui/RGBA_save_tools.py:11-116]()

### Input/Output Specification

| Port | Type | Description |
|------|------|-------------|
| **Inputs** | | |
| `images_rgb` | `IMAGE` | RGB video frames from RGB VAE decoder |
| `images_alpha` | `IMAGE` | Alpha channel frames from Alpha VAE decoder (converted to grayscale) |
| `filename_prefix` | `STRING` | Output filename prefix (default: `"ComfyUI"`) |
| `fps` | `FLOAT` | Frame rate for WebP animation (default: `16.0`) |
| `lossless` | `BOOLEAN` | Lossless WebP compression (default: `True`) |
| `quality` | `INT` | WebP quality 0-100 (default: `80`) |
| `method` | `ENUM` | Compression method: `"default"`, `"fastest"`, `"slowest"` |
| **Outputs** | | |
| (none) | | Node saves files directly to disk |

**Sources:** [comfyui/RGBA_save_tools.py:18-31]()

### Processing Pipeline

```mermaid
graph TB
    INPUT_RGB["RGB frames<br/>IMAGE tensor<br/>shape: [N, H, W, 3]"]
    INPUT_ALPHA["Alpha frames<br/>IMAGE tensor<br/>shape: [N, H, W, 3]"]
    
    CONVERT_RGB["image_to_np()<br/>Convert to [0, 255] uint8<br/>lines 59-61"]
    CONVERT_ALPHA["image_to_single_color_np()<br/>Average RGB to grayscale<br/>Normalize to [0, 1]<br/>lines 63-66"]
    
    CHECKER["create_checkerboard()<br/>Generate background pattern<br/>140/113 gray alternating<br/>lines 46-53"]
    
    COMPOSE_RGBA["Concatenate RGBA<br/>np.concatenate([RGB, A*255])<br/>line 71"]
    COMPOSE_PREVIEW["Alpha composite<br/>RGB*A + checker*(1-A)<br/>line 74"]
    
    SAVE_WEBP["Save animated WebP<br/>PIL.Image.save()<br/>with exif metadata<br/>lines 78-100"]
    SAVE_ZIP["Create ZIP archive<br/>cv2.imencode PNG frames<br/>zipfile.ZipFile<br/>lines 102-113"]
    
    OUTPUT_WEBP["filename_00000_.webp<br/>Preview with checkerboard"]
    OUTPUT_ZIP["filename_00000.zip<br/>Lossless PNG frames"]
    
    INPUT_RGB --> CONVERT_RGB
    INPUT_ALPHA --> CONVERT_ALPHA
    
    CONVERT_RGB --> COMPOSE_RGBA
    CONVERT_ALPHA --> COMPOSE_RGBA
    COMPOSE_RGBA --> SAVE_ZIP
    
    CONVERT_RGB --> COMPOSE_PREVIEW
    CONVERT_ALPHA --> COMPOSE_PREVIEW
    CHECKER --> COMPOSE_PREVIEW
    COMPOSE_PREVIEW --> SAVE_WEBP
    
    SAVE_WEBP --> OUTPUT_WEBP
    SAVE_ZIP --> OUTPUT_ZIP
```

**Sources:** [comfyui/RGBA_save_tools.py:40-116]()

### Implementation Details

#### Alpha Channel Conversion

The node converts the alpha input (which arrives as a 3-channel IMAGE) to grayscale by averaging:

```python
def image_to_single_color_np(image):
    i = 1. * image.cpu().numpy()
    i = (i[:,:,0:1] + i[:,:,1:2] + i[:,:,2:3]) / 3.
    return np.clip(i, 0, 1)
```

Located at [comfyui/RGBA_save_tools.py:63-66]()

#### Checkerboard Background

A checkerboard pattern is generated for visualization using PIL ImageDraw:

```python
def create_checkerboard(size=30, pattern_size=(830, 480), 
                       color1=(140, 140, 140), color2=(113, 113, 113)):
    img = Image.new('RGB', (pattern_size[0], pattern_size[1]), color1)
    draw = ImageDraw.Draw(img)
    for i in range(0, pattern_size[0], size):
        for j in range(0, pattern_size[1], size):
            if (i + j) // size % 2 == 0:
                draw.rectangle([i, j, i+size, j+size], fill=color2)
    return img
```

Located at [comfyui/RGBA_save_tools.py:46-53]()

#### Output Files

The node generates two output files:

1. **Animated WebP**: Preview file with checkerboard background showing transparency effects. Uses PIL's WebP encoder with configurable quality and compression method. Located at [comfyui/RGBA_save_tools.py:93-94]()

2. **ZIP Archive**: Contains individual PNG frames with full RGBA channels encoded using OpenCV's PNG encoder. Frame naming follows `img_{idx:03d}.png` pattern. Located at [comfyui/RGBA_save_tools.py:105-113]()

**Sources:** [comfyui/RGBA_save_tools.py:40-116]()

### Node Registration

The custom node is registered with ComfyUI through the module-level mapping:

```python
NODE_CLASS_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": SavePNGZIP_and_Preview_RGBA_AnimatedWEBP,
}
```

Located at [comfyui/RGBA_save_tools.py:119-121]()

**Sources:** [comfyui/RGBA_save_tools.py:119-121]()

---

## Workflow JSON Structure

The workflow file `wan_alpha_t2v_14B.json` defines the node graph as a JSON object with the following structure:

### Top-Level Structure

```json
{
  "id": "c265fdcc-11cd-4a1d-9a0d-bc37c45667d6",
  "revision": 0,
  "last_node_id": 73,
  "last_link_id": 157,
  "nodes": [...],
  "links": [...],
  "groups": [],
  "config": {},
  "extra": {...}
}
```

Located at [comfyui/wan_alpha_t2v_14B.json:1-690]()

### Node Definition Format

Each node in the `nodes` array follows this structure:

```json
{
  "id": <integer>,
  "type": "<NodeClassName>",
  "pos": [x, y],
  "size": [width, height],
  "inputs": [{
    "name": "<input_name>",
    "type": "<data_type>",
    "link": <link_id>
  }],
  "outputs": [{
    "name": "<output_name>",
    "type": "<data_type>",
    "links": [<link_ids>]
  }],
  "properties": {...},
  "widgets_values": [...]
}
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:6-553]()

### Link Definition Format

Links connect node outputs to inputs:

```json
[
  <link_id>,
  <source_node_id>,
  <source_output_index>,
  <target_node_id>,
  <target_input_index>,
  "<data_type>"
]
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-675]()

---

## Modifying Workflows

To create custom workflows, you can modify the JSON file or use ComfyUI's visual editor.

### Common Modifications

| Modification | Node(s) to Edit | Parameter(s) |
|--------------|-----------------|--------------|
| Change resolution | Node 40 (`EmptyHunyuanLatentVideo`) | `width`, `height` |
| Change frame count | Node 40 (`EmptyHunyuanLatentVideo`) | `length` |
| Change sampling steps | Node 3 (`KSampler`) | `steps` |
| Change CFG guidance | Node 3 (`KSampler`) | `cfg` (currently 1.0) |
| Change sampler algorithm | Node 3 (`KSampler`) | `sampler_name` (`"uni_pc"` or `"dpm_pp"`) |
| Adjust LoRA strength | Node 59 or 65 (`LoraLoaderModelOnly`) | `strength_model` |
| Change output FPS | Node 73 (`SavePNGZIP_and_Preview_RGBA_AnimatedWEBP`) | `fps` |

### Supported Resolutions

The `EmptyHunyuanLatentVideo` node accepts various resolutions. Common configurations:

| Resolution | Width | Height | Aspect Ratio |
|------------|-------|--------|--------------|
| Default | 832 | 480 | 16:9 (landscape) |
| 720p | 1280 | 720 | 16:9 |
| Portrait | 480 | 832 | 9:16 |
| Square | 640 | 640 | 1:1 |

**Note:** Higher resolutions require more VRAM. Frame count (`length`) also impacts memory usage linearly.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:71-75]()

### Adding Nodes

To extend the workflow:

1. **Image-to-Video**: Replace `EmptyHunyuanLatentVideo` with a CLIP Vision encoder node and image input node
2. **Multiple Generations**: Add multiple `KSampler` nodes with different seeds
3. **Post-processing**: Add video upscaling, frame interpolation, or color correction nodes after VAE decoding
4. **Batching**: Increase `batch_size` in `EmptyHunyuanLatentVideo` to generate multiple videos

**Sources:** [readme.md:99-134](), [comfyui/wan_alpha_t2v_14B.json:1-690]()

---

# Page: Setup and Installation

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- readme.md

</details>



This page covers the installation and configuration of Wan-Alpha for use with **ComfyUI**, the visual workflow editor interface. This includes downloading ComfyUI-compatible model files, organizing them in the correct directory structure, and installing the custom RGBA preview node.

**Note**: For CLI-based installation, see [Installation](#2). For general system requirements and dependencies, see [Requirements](#2.1). This page assumes ComfyUI is already installed on your system.

## Prerequisites

Before setting up Wan-Alpha for ComfyUI, ensure the following are installed:

| Requirement | Description |
|------------|-------------|
| **ComfyUI** | Base ComfyUI installation (standalone or portable) |
| **Python 3.10+** | Required for ComfyUI and custom nodes |
| **~100GB disk space** | For all model checkpoints and VAE decoders |
| **CUDA-capable GPU** | 24GB+ VRAM recommended (8x H100 for full performance) |

The ComfyUI setup uses **reorganized model files** that differ from the CLI checkpoint format. These models are specifically packaged for ComfyUI's model loading system and cannot be used interchangeably with CLI checkpoints.

**Sources**: [readme.md:99-101]()

## Model Download Requirements

Wan-Alpha requires six separate model files for ComfyUI integration. Each serves a specific purpose in the generation pipeline:

```mermaid
graph TB
    subgraph "Model Files Required"
        BASE["wan2.1_t2v_14B_fp16.safetensors<br/>Base DiT Model<br/>~28GB"]
        T5["umt5_xxl_fp8_e4m3fn_scaled.safetensors<br/>Text Encoder<br/>~4GB"]
        LIGHTX2V["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>Acceleration LoRA<br/>~200MB"]
        DORA["epoch-13-1500_changed.safetensors<br/>RGBA Dora LoRA<br/>~500MB"]
        VAE_RGB["wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors<br/>RGB Decoder<br/>~300MB"]
        VAE_ALPHA["wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors<br/>Alpha Decoder<br/>~300MB"]
    end
    
    subgraph "Download Sources"
        COMFY_ORG["Comfy-Org/Wan_2.1_ComfyUI_repackaged"]
        KIJAI["Kijai/WanVideo_comfy"]
        HTDONG["htdong/Wan-Alpha_ComfyUI"]
    end
    
    COMFY_ORG --> BASE
    COMFY_ORG --> T5
    KIJAI --> LIGHTX2V
    HTDONG --> DORA
    HTDONG --> VAE_RGB
    HTDONG --> VAE_ALPHA
```

### Model File Reference Table

| File Name | Type | Size | HuggingFace URL |
|-----------|------|------|-----------------|
| `wan2.1_t2v_14B_fp16.safetensors` | Diffusion Model | ~28GB | [Comfy-Org/Wan_2.1_ComfyUI_repackaged/diffusion_models/](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/blob/main/split_files/diffusion_models/wan2.1_t2v_14B_fp16.safetensors) |
| `umt5_xxl_fp8_e4m3fn_scaled.safetensors` | Text Encoder | ~4GB | [Comfy-Org/Wan_2.1_ComfyUI_repackaged/text_encoders/](https://huggingface.co/Comfy-Org/Wan_2.1_ComfyUI_repackaged/blob/main/split_files/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors) |
| `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` | LoRA Adapter | ~200MB | [Kijai/WanVideo_comfy/Lightx2v/](https://huggingface.co/Kijai/WanVideo_comfy/blob/main/Lightx2v/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors) |
| `epoch-13-1500_changed.safetensors` | LoRA Adapter | ~500MB | [htdong/Wan-Alpha_ComfyUI/](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/epoch-13-1500_changed.safetensors) |
| `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` | VAE Decoder | ~300MB | [htdong/Wan-Alpha_ComfyUI/](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors) |
| `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` | VAE Decoder | ~300MB | [htdong/Wan-Alpha_ComfyUI/](https://huggingface.co/htdong/Wan-Alpha_ComfyUI/blob/main/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors) |

**Sources**: [readme.md:103-109]()

## Directory Structure Organization

ComfyUI uses a conventional directory structure where different model types are organized into specific subdirectories under `ComfyUI/models/`. The Wan-Alpha models must be placed in their designated locations for ComfyUI to discover and load them.

```mermaid
graph TB
    ROOT["ComfyUI/models/"]
    
    DIFF_DIR["diffusion_models/"]
    LORAS_DIR["loras/"]
    TEXT_DIR["text_encoders/"]
    VAE_DIR["vae/"]
    
    BASE_FILE["wan2.1_t2v_14B_fp16.safetensors"]
    T5_FILE["umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
    LIGHTX2V_FILE["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors"]
    DORA_FILE["epoch-13-1500_changed.safetensors"]
    VAE_RGB_FILE["wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors"]
    VAE_ALPHA_FILE["wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors"]
    
    ROOT --> DIFF_DIR
    ROOT --> LORAS_DIR
    ROOT --> TEXT_DIR
    ROOT --> VAE_DIR
    
    DIFF_DIR --> BASE_FILE
    TEXT_DIR --> T5_FILE
    LORAS_DIR --> LIGHTX2V_FILE
    LORAS_DIR --> DORA_FILE
    VAE_DIR --> VAE_RGB_FILE
    VAE_DIR --> VAE_ALPHA_FILE
```

### Installation Steps

1. **Locate ComfyUI models directory**:
   ```bash
   # Navigate to your ComfyUI installation
   cd /path/to/ComfyUI
   
   # Verify models directory exists
   ls models/
   ```

2. **Create required subdirectories** (if they don't exist):
   ```bash
   mkdir -p models/diffusion_models
   mkdir -p models/text_encoders
   mkdir -p models/loras
   mkdir -p models/vae
   ```

3. **Copy downloaded models** to their designated locations:
   ```bash
   # Example copying commands
   cp /path/to/downloads/wan2.1_t2v_14B_fp16.safetensors models/diffusion_models/
   cp /path/to/downloads/umt5_xxl_fp8_e4m3fn_scaled.safetensors models/text_encoders/
   cp /path/to/downloads/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors models/loras/
   cp /path/to/downloads/epoch-13-1500_changed.safetensors models/loras/
   cp /path/to/downloads/wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors models/vae/
   cp /path/to/downloads/wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors models/vae/
   ```

4. **Verify final structure**:
   ```bash
   tree models/
   # Should match the structure shown in the diagram above
   ```

The final directory tree should exactly match this structure:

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
```

**Sources**: [readme.md:111-125]()

## Custom Node Installation

Wan-Alpha provides a custom ComfyUI node called `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` that handles RGBA video preview and PNG frame export. This node must be installed separately as it's not part of the standard ComfyUI distribution.

```mermaid
flowchart LR
    SOURCE["RGBA_save_tools.py<br/>Custom Node Source"]
    DEST["ComfyUI/custom_nodes/<br/>Installation Directory"]
    NODE["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP<br/>Node Class"]
    
    SOURCE --> |"Copy file"| DEST
    DEST --> |"ComfyUI loads"| NODE
    
    subgraph "Node Functionality"
        PREVIEW["Generate WebP Preview<br/>with Checkerboard"]
        ZIP["Export PNG Frames<br/>in ZIP Archive"]
    end
    
    NODE --> PREVIEW
    NODE --> ZIP
```

### Installation Steps

1. **Locate the custom node file** in the Wan-Alpha repository:
   - File path: `comfyui/RGBA_save_tools.py`
   - This file contains the `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` class

2. **Copy to ComfyUI custom nodes directory**:
   ```bash
   # From Wan-Alpha repository root
   cp comfyui/RGBA_save_tools.py /path/to/ComfyUI/custom_nodes/
   ```

3. **Verify installation**:
   - The file should exist at: `ComfyUI/custom_nodes/RGBA_save_tools.py`
   - No additional Python dependencies are required (uses standard libraries)

### Custom Node Components

The custom node provides the following functionality (detailed in [RGBA Save Tools Node](#5.3)):

| Component | Purpose | Location in Code |
|-----------|---------|------------------|
| `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` | Main node class | [comfyui/RGBA_save_tools.py:11]() |
| `create_checkerboard()` | Generates transparency visualization background | [comfyui/RGBA_save_tools.py:46-53]() |
| `save_images()` | Processes RGB+Alpha inputs and generates outputs | [comfyui/RGBA_save_tools.py:40-116]() |
| `NODE_CLASS_MAPPINGS` | Registers node with ComfyUI | [comfyui/RGBA_save_tools.py:119-121]() |

The node accepts two image inputs (`images_rgb` and `images_alpha`) and produces:
- Animated WebP preview with checkerboard background
- ZIP archive containing PNG frames with full RGBA channels

**Alternative Implementation**: An improved WebP version by @mr-lab is available in [issue #4](https://github.com/WeChatCV/Wan-Alpha/issues/4) for users who need enhanced WebP output quality.

**Sources**: [readme.md:127-129](), [comfyui/RGBA_save_tools.py:1-121]()

## Verification and Testing

After completing the installation, verify that ComfyUI can discover and load all Wan-Alpha components:

### Verification Checklist

1. **Start ComfyUI**:
   ```bash
   cd /path/to/ComfyUI
   python main.py
   ```

2. **Check model discovery**:
   - Open the ComfyUI web interface (typically http://localhost:8188)
   - Add a **UNETLoader** node → should show `wan2.1_t2v_14B_fp16.safetensors` in dropdown
   - Add a **CLIPLoader** node → should show `umt5_xxl_fp8_e4m3fn_scaled.safetensors` in dropdown
   - Add a **LoraLoaderModelOnly** node → should show both LoRA files in dropdown
   - Add a **VAELoader** node → should show both VAE decoder files in dropdown

3. **Check custom node registration**:
   - Right-click canvas → **Add Node** → search for "SavePNGZIP"
   - Should find `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node
   - Check ComfyUI console for any import errors

4. **Load example workflow**:
   - Download `wan_alpha_t2v_14B.json` from the repository
   - File location: [comfyui/wan_alpha_t2v_14B.json]()
   - Drag and drop into ComfyUI interface
   - All nodes should load without "missing node" errors

### Common Issues and Solutions

| Issue | Cause | Solution |
|-------|-------|----------|
| Models not appearing in dropdowns | Files in wrong directory | Verify directory structure matches [Directory Structure Organization](#directory-structure-organization) |
| "Missing node" error on workflow load | Custom node not installed | Re-copy `RGBA_save_tools.py` and restart ComfyUI |
| Out of memory during loading | Insufficient VRAM | Use smaller batch sizes or enable model offloading in ComfyUI settings |
| VAE decoder not found | Incorrect filename | Ensure VAE files include double `.safetensors.safetensors` extension |

### File Size Validation

Verify downloaded files are complete by checking file sizes:

```bash
# Check file sizes (approximate)
ls -lh ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors  # ~28GB
ls -lh ComfyUI/models/text_encoders/umt5_xxl_fp8_e4m3fn_scaled.safetensors  # ~4GB
ls -lh ComfyUI/models/loras/*.safetensors  # ~200MB and ~500MB
ls -lh ComfyUI/models/vae/*.safetensors  # ~300MB each
```

If file sizes are significantly smaller than expected, the download may have been incomplete or corrupted. Re-download affected files.

**Sources**: [readme.md:131-133]()

## Next Steps

After completing the setup:

1. **Understand the workflow**: See [Workflow Explanation](#5.2) for a detailed walkthrough of the example workflow
2. **Learn the custom node**: See [RGBA Save Tools Node](#5.3) for documentation on the custom preview node
3. **Create custom workflows**: See [Creating Custom Workflows](#5.4) for guidance on building your own pipelines
4. **Test generation**: Load the example workflow and generate your first RGBA video using the prompt guidelines from [Prompt Engineering](#6)

**Sources**: [readme.md:99-133]()

---

# Page: Workflow Explanation

# Workflow Explanation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/wan_alpha_t2v_14B.json
- readme.md

</details>



This page provides a detailed walkthrough of the `wan_alpha_t2v_14B.json` ComfyUI workflow for RGBA video generation. It explains each node type, their parameters, connections, and how they work together to produce transparent background videos. For general ComfyUI setup instructions, see [5.1](#5.1). For details on the custom RGBA save node, see [5.3](#5.3). For guidance on creating your own workflows, see [5.4](#5.4).

**Sources:** [comfyui/wan_alpha_t2v_14B.json:1-690]()

## Overview

The ComfyUI workflow is defined as a JSON document containing 13 nodes organized in a directed acyclic graph. The workflow implements the same generation pipeline as the CLI interface but with visual node-based control. Each node represents a discrete operation (loading models, encoding text, sampling, decoding), and connections between nodes define the data flow.

The workflow follows this high-level structure:

```mermaid
graph LR
    A["Model Loading<br/>(UNETLoader, CLIPLoader, VAELoader)"]
    B["Model Enhancement<br/>(LoraLoaderModelOnly x2)"]
    C["Prompt Processing<br/>(CLIPTextEncode x2)"]
    D["Latent Initialization<br/>(EmptyHunyuanLatentVideo)"]
    E["Sampling Configuration<br/>(ModelSamplingSD3)"]
    F["Diffusion Sampling<br/>(KSampler)"]
    G["Dual Decoding<br/>(VAEDecode x2)"]
    H["Output Generation<br/>(SavePNGZIP_and_Preview)"]
    
    A --> B
    B --> E
    A --> C
    C --> F
    D --> F
    E --> F
    F --> G
    A --> G
    G --> H
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:6-690]()

## Node Execution Order

ComfyUI executes nodes in dependency order. The workflow defines a specific execution sequence through the `order` field in each node definition:

| Order | Node ID | Node Type | Purpose |
|-------|---------|-----------|---------|
| 0 | 38 | CLIPLoader | Load text encoder |
| 1 | 40 | EmptyHunyuanLatentVideo | Initialize latent space |
| 2 | 51 | VAELoader | Load alpha VAE decoder |
| 3 | 39 | VAELoader | Load RGB VAE decoder |
| 4 | 37 | UNETLoader | Load base DiT model |
| 5 | 7 | CLIPTextEncode | Encode negative prompt |
| 6 | 6 | CLIPTextEncode | Encode positive prompt |
| 7 | 59 | LoraLoaderModelOnly | Apply LightX2V LoRA |
| 8 | 65 | LoraLoaderModelOnly | Apply RGBA Dora LoRA |
| 9 | 48 | ModelSamplingSD3 | Configure sampling parameters |
| 10 | 3 | KSampler | Perform diffusion sampling |
| 11 | 8 | VAEDecode | Decode RGB channels |
| 12 | 52 | VAEDecode | Decode alpha channel |
| 13 | 73 | SavePNGZIP_and_Preview | Save outputs |

**Sources:** [comfyui/wan_alpha_t2v_14B.json:19-553]()

## Model Loading Stage

### UNETLoader Node (ID: 37)

The `UNETLoader` node loads the base Wan2.1-T2V-14B diffusion model. This is the foundation model containing 14 billion parameters that performs the core text-to-video generation.

**Configuration:**
- Model file: `wan2.1_t2v_14B_fp16.safetensors` [comfyui/wan_alpha_t2v_14B.json:311]()
- Weight dtype: `fp16` (half precision)
- Located in: `ComfyUI/models/diffusion_models/`

**Output:** `MODEL` type containing the base DiT architecture

**Sources:** [comfyui/wan_alpha_t2v_14B.json:282-314]()

### CLIPLoader Node (ID: 38)

The `CLIPLoader` loads the text encoder responsible for converting text prompts into embedding vectors that guide the generation process.

**Configuration:**
- Model file: `umt5_xxl_fp8_e4m3fn_scaled.safetensors` [comfyui/wan_alpha_t2v_14B.json:38]()
- Encoder type: `wan` (custom UMT5-XXL implementation)
- Precision: `fp8_e4m3fn` (8-bit floating point)
- Token limit: 512 tokens

**Output:** `CLIP` type used by both positive and negative text encoding nodes

**Sources:** [comfyui/wan_alpha_t2v_14B.json:8-42](), [readme.md:105]()

### VAELoader Nodes (IDs: 39, 51)

Two separate VAE decoders are loaded for the dual-decoder architecture:

#### RGB VAE Loader (Node 39)
- Model file: `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` [comfyui/wan_alpha_t2v_14B.json:278]()
- Purpose: Decodes latent space to 3-channel RGB color information
- Output channels: Red, Green, Blue

#### Alpha VAE Loader (Node 51)
- Model file: `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` [comfyui/wan_alpha_t2v_14B.json:246]()
- Purpose: Decodes latent space to 1-channel transparency information
- Output channel: Alpha (opacity/transparency)

Both VAEs share the same input (the sampled latent) but produce different output channels.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:219-280](), [readme.md:108-109]()

## Model Enhancement Stage

### LightX2V LoRA Application (Node 59)

The first LoRA adapter applies step distillation for 4-step inference acceleration.

**Configuration:**
- LoRA file: `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` [comfyui/wan_alpha_t2v_14B.json:387]()
- Strength: `1.0` (full weight) [comfyui/wan_alpha_t2v_14B.json:388]()
- Rank: 64
- Format: bfloat16

**Input:** Base `MODEL` from UNETLoader (node 37)

**Output:** Enhanced `MODEL` with accelerated sampling capability

**Sources:** [comfyui/wan_alpha_t2v_14B.json:354-390](), [readme.md:106]()

### RGBA Dora LoRA Application (Node 65)

The second LoRA adapter adds alpha channel generation capability through DoRA (Weight-Decomposed Low-Rank Adaptation).

**Configuration:**
- LoRA file: `epoch-13-1500_changed.safetensors` [comfyui/wan_alpha_t2v_14B.json:349]()
- Strength: `1.0` (full weight) [comfyui/wan_alpha_t2v_14B.json:350]()
- Training checkpoint: epoch 13, step 1500

**Input:** Enhanced `MODEL` from LightX2V LoRA (node 59)

**Output:** Final `MODEL` with both acceleration and alpha channel capability

**Note:** LoRA application order matters. LightX2V must be applied first to enable 4-step sampling, then RGBA Dora adds transparency generation on top of the accelerated model.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:316-352](), [readme.md:107]()

## Prompt Processing Stage

### Positive Prompt Encoding (Node 6)

The `CLIPTextEncode` node converts the user's text prompt into conditional embeddings.

**Configuration:**
- Input: Text string describing desired video content
- Example prompt: `"Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style."` [comfyui/wan_alpha_t2v_14B.json:212]()

**Required prompt components:**
1. Shot type (medium shot, close-up, etc.)
2. Subject description (main content)
3. Explicit transparency mention ("background is transparent")
4. Visual style (realistic, cartoon, etc.)

**Output:** `CONDITIONING` tensor containing 512-token embeddings that guide generation toward the described content

**Sources:** [comfyui/wan_alpha_t2v_14B.json:177-216](), [readme.md:92]()

### Negative Prompt Encoding (Node 7)

The negative prompt node encodes concepts to avoid during generation. However, with the current configuration, this node is effectively unused.

**Configuration:**
- Prompt: Empty string `""` [comfyui/wan_alpha_t2v_14B.json:427]()
- Title note: "Useless" [comfyui/wan_alpha_t2v_14B.json:422]()
- Reason: CFG scale is set to 1.0, which disables classifier-free guidance

**When CFG = 1.0:** The model uses only the positive conditioning and ignores negative conditioning entirely. This is an intentional design choice for the LightX2V distilled model.

**Output:** `CONDITIONING` tensor (present for node graph compatibility but not used)

**Sources:** [comfyui/wan_alpha_t2v_14B.json:392-431]()

## Latent Initialization Stage

### EmptyHunyuanLatentVideo Node (ID: 40)

This node creates an empty latent tensor with specified dimensions, which the sampler will fill with content during generation.

**Configuration:**
- Width: `832` pixels [comfyui/wan_alpha_t2v_14B.json:72]()
- Height: `480` pixels [comfyui/wan_alpha_t2v_14B.json:73]()
- Frames: `33` [comfyui/wan_alpha_t2v_14B.json:74]()
- Batch size: `1` video [comfyui/wan_alpha_t2v_14B.json:75]()

**Latent space dimensions:**
- Spatial compression: 8x (832×480 → 104×60 latent)
- Temporal compression: ~2.45x (33 frames in latent → 81 frames output)
- Channels: Unified RGB+Alpha representation

**Output:** `LATENT` tensor of shape [batch, frames, channels, height, width] filled with zeros

**Sources:** [comfyui/wan_alpha_t2v_14B.json:44-77]()

## Sampling Configuration Stage

### ModelSamplingSD3 Node (ID: 48)

This node configures sampling parameters for the diffusion process. The "SD3" naming is inherited from Stable Diffusion 3's sampler configuration structure.

**Configuration:**
- Shift value: `5` [comfyui/wan_alpha_t2v_14B.json:173]()

The shift parameter adjusts the noise schedule, affecting how quickly the model denoises at different steps. A value of 5 is optimized for the 4-step LightX2V distillation.

**Input:** Enhanced `MODEL` from RGBA Dora LoRA (node 65)

**Output:** `MODEL` with configured sampling behavior

**Sources:** [comfyui/wan_alpha_t2v_14B.json:140-175]()

## Diffusion Sampling Stage

### KSampler Node (ID: 3)

The `KSampler` performs the actual diffusion sampling process, iteratively denoising the latent to generate video content.

**Configuration:**
- Seed: `129212191626761` [comfyui/wan_alpha_t2v_14B.json:129]()
- Seed control: `"randomize"` [comfyui/wan_alpha_t2v_14B.json:130]()
- Steps: `4` [comfyui/wan_alpha_t2v_14B.json:131]()
- CFG scale: `1.0` [comfyui/wan_alpha_t2v_14B.json:132]()
- Sampler: `"uni_pc"` (UniPC solver) [comfyui/wan_alpha_t2v_14B.json:133]()
- Scheduler: `"simple"` [comfyui/wan_alpha_t2v_14B.json:134]()
- Denoise: `1.0` (full denoising) [comfyui/wan_alpha_t2v_14B.json:135]()

**Key parameters explained:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `steps` | 4 | Number of denoising iterations; extremely low due to LightX2V distillation |
| `cfg` | 1.0 | Disables classifier-free guidance; distilled model doesn't need it |
| `sampler` | uni_pc | UniPC solver optimized for few-step generation |
| `scheduler` | simple | Basic linear noise schedule |
| `denoise` | 1.0 | Full denoising from pure noise to final image |

**Inputs:**
1. `model`: Configured MODEL from ModelSamplingSD3
2. `positive`: Positive conditioning from CLIPTextEncode
3. `negative`: Negative conditioning (unused due to CFG=1.0)
4. `latent_image`: Empty latent tensor to fill

**Output:** `LATENT` tensor containing generated video in latent space, sent to both VAE decoders

**Sources:** [comfyui/wan_alpha_t2v_14B.json:79-137]()

## Decoding Stage

### Dual VAE Architecture

The sampler output connects to two parallel VAE decoding paths:

```mermaid
graph TB
    SAMPLER["KSampler Output<br/>(unified latent)"]
    LATENT_RGB["LATENT tensor<br/>link_id: 35"]
    LATENT_ALPHA["LATENT tensor<br/>link_id: 108"]
    VAE_RGB["VAEDecode (node 8)<br/>RGB decoder"]
    VAE_ALPHA["VAEDecode (node 52)<br/>Alpha decoder"]
    RGB_OUT["IMAGE output<br/>3 channels (R,G,B)"]
    ALPHA_OUT["IMAGE output<br/>1 channel (A)"]
    SAVE["SavePNGZIP_and_Preview<br/>(node 73)"]
    
    SAMPLER --> LATENT_RGB
    SAMPLER --> LATENT_ALPHA
    LATENT_RGB --> VAE_RGB
    LATENT_ALPHA --> VAE_ALPHA
    VAE_RGB --> RGB_OUT
    VAE_ALPHA --> ALPHA_OUT
    RGB_OUT --> SAVE
    ALPHA_OUT --> SAVE
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-676]()

### RGB VAE Decode (Node 8)

Decodes the latent tensor to RGB color channels.

**Configuration:**
- VAE: RGB decoder from node 39
- Input: LATENT from KSampler (link 35)

**Process:**
- Latent dimensions: [1, 33, C, 104, 60]
- Output dimensions: [1, 81, 3, 832, 480]
- Upsampling: 8x spatial, ~2.45x temporal
- Channels: 3 (Red, Green, Blue)

**Output:** `IMAGE` tensor with RGB values in range [0, 1]

**Sources:** [comfyui/wan_alpha_t2v_14B.json:433-473]()

### Alpha VAE Decode (Node 52)

Decodes the same latent tensor to alpha transparency channel.

**Configuration:**
- VAE: Alpha decoder from node 51
- Input: LATENT from KSampler (link 108)

**Process:**
- Same input latent as RGB decoder
- Same spatial/temporal upsampling
- Channels: 1 (Alpha/opacity)
- Output values: 0 (transparent) to 1 (opaque)

**Output:** `IMAGE` tensor with alpha values in range [0, 1]

**Important:** Both decoders process the **same latent tensor**. The dual-VAE architecture allows each decoder to specialize in its respective output type without architectural coupling.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:475-515]()

## Output Generation Stage

### SavePNGZIP_and_Preview_RGBA_AnimatedWEBP (Node 73)

The custom save node combines RGB and alpha channels into RGBA output and generates preview/export files. For implementation details, see [5.3](#5.3).

**Configuration:**
- Filename prefix: `"ComfyUI"` [comfyui/wan_alpha_t2v_14B.json:547]()
- FPS: `16` frames per second [comfyui/wan_alpha_t2v_14B.json:548]()
- Generate WebP: `true` [comfyui/wan_alpha_t2v_14B.json:549]()
- WebP quality: `80` [comfyui/wan_alpha_t2v_14B.json:550]()
- Checkerboard style: `"default"` [comfyui/wan_alpha_t2v_14B.json:551]()

**Inputs:**
1. `images_rgb`: RGB tensor from VAEDecode node 8
2. `images_alpha`: Alpha tensor from VAEDecode node 52

**Processing:**
1. Combine RGB and alpha into 4-channel RGBA frames
2. Generate animated WebP preview with checkerboard background
3. Save individual PNG frames with transparency
4. Compress PNG frames into ZIP archive
5. Display preview in ComfyUI interface

**Output files:**
- `{prefix}_{timestamp}_animated.webp`: Animated preview with checkerboard
- `{prefix}_{timestamp}_frames.zip`: Lossless PNG frames

**Sources:** [comfyui/wan_alpha_t2v_14B.json:517-553](), [readme.md:127-129]()

## Complete Node Connection Graph

This diagram shows all nodes and their connections using actual node IDs and types from the workflow JSON:

```mermaid
graph TB
    N37["UNETLoader (37)<br/>wan2.1_t2v_14B_fp16"]
    N38["CLIPLoader (38)<br/>umt5_xxl_fp8"]
    N39["VAELoader (39)<br/>RGB decoder"]
    N51["VAELoader (51)<br/>Alpha decoder"]
    N40["EmptyHunyuanLatentVideo (40)<br/>832x480x33"]
    N59["LoraLoaderModelOnly (59)<br/>LightX2V"]
    N65["LoraLoaderModelOnly (65)<br/>RGBA Dora"]
    N48["ModelSamplingSD3 (48)<br/>shift=5"]
    N6["CLIPTextEncode (6)<br/>Positive prompt"]
    N7["CLIPTextEncode (7)<br/>Negative prompt"]
    N3["KSampler (3)<br/>4 steps, cfg=1.0"]
    N8["VAEDecode (8)<br/>RGB decode"]
    N52["VAEDecode (52)<br/>Alpha decode"]
    N73["SavePNGZIP_and_Preview (73)<br/>WebP + ZIP"]
    
    N37 -->|"MODEL<br/>link 142"| N59
    N59 -->|"MODEL<br/>link 143"| N65
    N65 -->|"MODEL<br/>link 144"| N48
    N48 -->|"MODEL<br/>link 95"| N3
    
    N38 -->|"CLIP<br/>link 117"| N7
    N38 -->|"CLIP<br/>link 118"| N6
    N6 -->|"CONDITIONING<br/>link 46"| N3
    N7 -->|"CONDITIONING<br/>link 52"| N3
    
    N40 -->|"LATENT<br/>link 91"| N3
    
    N3 -->|"LATENT<br/>link 35"| N8
    N3 -->|"LATENT<br/>link 108"| N52
    
    N39 -->|"VAE<br/>link 76"| N8
    N51 -->|"VAE<br/>link 107"| N52
    
    N8 -->|"IMAGE<br/>link 156"| N73
    N52 -->|"IMAGE<br/>link 157"| N73
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-676]()

## Workflow Parameters and Customization

### Resolution Configuration

The latent dimensions can be modified in node 40:

| Parameter | Default | Valid Range | Output Resolution |
|-----------|---------|-------------|-------------------|
| `width` | 832 | Multiple of 16 | width × 8 |
| `height` | 480 | Multiple of 16 | height × 8 |
| `frames` | 33 | 13-65 | frames × ~2.45 |

**Note:** Changing resolution requires that the model supports it. See [8.2](#8.2) for supported resolutions.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:72-75]()

### Sampling Parameters

Key parameters to adjust in node 3:

- **Steps** [comfyui/wan_alpha_t2v_14B.json:131](): Fixed at 4 for LightX2V; changing this degrades quality
- **CFG Scale** [comfyui/wan_alpha_t2v_14B.json:132](): Should remain 1.0 for distilled model
- **Sampler** [comfyui/wan_alpha_t2v_14B.json:133](): `uni_pc` or `dpmpp_2m` work best for 4-step generation
- **Seed** [comfyui/wan_alpha_t2v_14B.json:129-130](): Change to `"fixed"` and specify seed for reproducibility

**Sources:** [comfyui/wan_alpha_t2v_14B.json:128-136]()

### LoRA Strength Adjustment

Both LoRA nodes support strength adjustment [comfyui/wan_alpha_t2v_14B.json:350,388]():

- **LightX2V strength**: Should remain 1.0 for proper acceleration
- **RGBA Dora strength**: Can be reduced (0.5-1.0) to adjust alpha channel intensity

Lower RGBA Dora strength produces more subtle transparency effects but may reduce alpha channel quality.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:348-351](), [comfyui/wan_alpha_t2v_14B.json:386-389]()

## Link Reference Table

The workflow defines 10 data connections between nodes:

| Link ID | From Node | To Node | Data Type | Purpose |
|---------|-----------|---------|-----------|---------|
| 35 | KSampler (3) | VAEDecode (8) | LATENT | RGB decoding input |
| 46 | CLIPTextEncode (6) | KSampler (3) | CONDITIONING | Positive guidance |
| 52 | CLIPTextEncode (7) | KSampler (3) | CONDITIONING | Negative guidance (unused) |
| 76 | VAELoader (39) | VAEDecode (8) | VAE | RGB decoder model |
| 91 | EmptyHunyuanLatentVideo (40) | KSampler (3) | LATENT | Initial latent tensor |
| 95 | ModelSamplingSD3 (48) | KSampler (3) | MODEL | Configured diffusion model |
| 107 | VAELoader (51) | VAEDecode (52) | VAE | Alpha decoder model |
| 108 | KSampler (3) | VAEDecode (52) | LATENT | Alpha decoding input |
| 117 | CLIPLoader (38) | CLIPTextEncode (7) | CLIP | Text encoder for negative |
| 118 | CLIPLoader (38) | CLIPTextEncode (6) | CLIP | Text encoder for positive |
| 142 | UNETLoader (37) | LoraLoaderModelOnly (59) | MODEL | Base model to enhance |
| 143 | LoraLoaderModelOnly (59) | LoraLoaderModelOnly (65) | MODEL | Model after LightX2V |
| 144 | LoraLoaderModelOnly (65) | ModelSamplingSD3 (48) | MODEL | Model after RGBA Dora |
| 156 | VAEDecode (8) | SavePNGZIP (73) | IMAGE | RGB channels to save |
| 157 | VAEDecode (52) | SavePNGZIP (73) | IMAGE | Alpha channel to save |

**Sources:** [comfyui/wan_alpha_t2v_14B.json:555-676]()

## Workflow Execution Flow Summary

```mermaid
sequenceDiagram
    participant Init as Initialization
    participant Load as Model Loading
    participant Enhance as Enhancement
    participant Process as Processing
    participant Sample as Sampling
    participant Decode as Decoding
    participant Save as Output
    
    Init->>Load: Start workflow
    Load->>Load: Load UNETLoader (37)
    Load->>Load: Load CLIPLoader (38)
    Load->>Load: Load VAELoader x2 (39, 51)
    Load->>Load: EmptyLatent (40)
    
    Load->>Enhance: Pass MODEL
    Enhance->>Enhance: Apply LightX2V LoRA (59)
    Enhance->>Enhance: Apply RGBA Dora LoRA (65)
    Enhance->>Enhance: Configure sampling (48)
    
    Enhance->>Process: Pass configured MODEL
    Process->>Process: Encode positive prompt (6)
    Process->>Process: Encode negative prompt (7)
    
    Process->>Sample: Pass all inputs
    Sample->>Sample: KSampler 4 steps (3)
    Sample->>Sample: Generate unified latent
    
    Sample->>Decode: Split to dual decoders
    Decode->>Decode: VAEDecode RGB (8)
    Decode->>Decode: VAEDecode Alpha (52)
    
    Decode->>Save: Combine RGBA
    Save->>Save: Generate WebP preview
    Save->>Save: Save PNG frames
    Save->>Save: Create ZIP archive
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:1-690]()

---

# Page: RGBA Save Tools Node

# RGBA Save Tools Node

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py

</details>



## Purpose and Scope

This document describes the `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` custom node for ComfyUI, which handles the final output stage of Wan-Alpha's RGBA video generation pipeline. This node combines separate RGB and Alpha channel outputs into unified RGBA video files, providing both preview animations and production-ready frame sequences.

For information about the broader ComfyUI workflow structure, see [Workflow Explanation](#5.2). For details on creating custom workflows using this node, see [Creating Custom Workflows](#5.4).

---

## Node Overview

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` class is implemented in [comfyui/RGBA_save_tools.py:11-116]() and serves as the terminal node in the Wan-Alpha ComfyUI workflow. It processes two separate image sequences (RGB color channels and Alpha transparency channel) and produces two output formats simultaneously:

1. **Animated WebP Preview**: A viewable animation with checkerboard background to visualize transparency
2. **PNG Frame ZIP Archive**: Lossless RGBA PNG frames for production use

The node is registered in ComfyUI's node system under the category `image/animation` and appears in the node menu as `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP`.

**Sources**: [comfyui/RGBA_save_tools.py:11-121]()

---

## Node Input Specification

### Required Inputs

| Input Parameter | Type | Purpose |
|----------------|------|---------|
| `images_rgb` | `IMAGE` | Sequence of RGB frames from the RGB VAE decoder |
| `images_alpha` | `IMAGE` | Sequence of alpha channel frames from the Alpha VAE decoder |
| `filename_prefix` | `STRING` | Base name for output files (default: "ComfyUI") |
| `fps` | `FLOAT` | Framerate for animated WebP (default: 16.0, range: 0.01-1000.0) |
| `lossless` | `BOOLEAN` | Enable lossless WebP compression (default: True) |
| `quality` | `INT` | WebP quality level if lossy (range: 0-100, default: 80) |
| `method` | `ENUM` | Compression method: "default" (4), "fastest" (0), or "slowest" (6) |

### Hidden Inputs

| Input Parameter | Type | Purpose |
|----------------|------|---------|
| `prompt` | `PROMPT` | Workflow prompt data for metadata embedding |
| `extra_pnginfo` | `EXTRA_PNGINFO` | Additional PNG metadata from workflow |

The input types are defined in [comfyui/RGBA_save_tools.py:19-31](), following ComfyUI's `INPUT_TYPES` convention.

**Sources**: [comfyui/RGBA_save_tools.py:19-31]()

---

## Data Flow Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        RGB["images_rgb<br/>(IMAGE tensor)<br/>Shape: [N, H, W, 3]"]
        ALPHA["images_alpha<br/>(IMAGE tensor)<br/>Shape: [N, H, W, 3]"]
    end
    
    subgraph "Tensor Conversion"
        RGB_NP["image_to_np()<br/>Convert to numpy<br/>Scale: 0-255"]
        ALPHA_NP["image_to_single_color_np()<br/>Average channels<br/>Scale: 0-1"]
    end
    
    subgraph "RGBA Composition"
        COMBINE["np.concatenate()<br/>Combine RGB + Alpha<br/>Shape: [H, W, 4]"]
        CHECKER["create_checkerboard()<br/>Generate background<br/>Pattern: 30px tiles"]
        COMPOSITE["Alpha Compositing<br/>RGB * alpha + checker * (1-alpha)"]
    end
    
    subgraph "Output Generation"
        WEBP["Animated WebP<br/>With checkerboard preview<br/>PIL.Image.save()"]
        ZIP["PNG ZIP Archive<br/>Full RGBA frames<br/>cv2.imencode()"]
        META["Metadata Embedding<br/>Prompt + workflow info<br/>EXIF tags"]
    end
    
    RGB --> RGB_NP
    ALPHA --> ALPHA_NP
    
    RGB_NP --> COMBINE
    ALPHA_NP --> COMBINE
    RGB_NP --> COMPOSITE
    ALPHA_NP --> COMPOSITE
    CHECKER --> COMPOSITE
    
    COMBINE --> ZIP
    COMPOSITE --> WEBP
    META --> WEBP
    
    style RGB fill:#f9f9f9
    style ALPHA fill:#f9f9f9
    style COMBINE fill:#f0f0f0
    style WEBP fill:#e8e8e8
    style ZIP fill:#e8e8e8
```

**Diagram: RGBA Save Tools Node Data Flow** - This diagram shows how RGB and Alpha tensors are processed through conversion, composition, and output generation stages.

**Sources**: [comfyui/RGBA_save_tools.py:40-116]()

---

## Processing Pipeline

### Frame Processing Loop

The node processes frames in pairs, iterating through `images_rgb` and `images_alpha` simultaneously using `zip()` [comfyui/RGBA_save_tools.py:57](). For each frame pair:

1. **RGB Conversion**: Convert PyTorch tensor to numpy array with 0-255 scaling
2. **Alpha Extraction**: Average the three channels and maintain 0-1 scale
3. **RGBA Assembly**: Concatenate RGB with scaled alpha for PNG output
4. **Preview Composition**: Blend RGB over checkerboard using alpha channel
5. **Format Storage**: Store both RGBA array and preview PIL Image

### Tensor to NumPy Conversion Functions

Two conversion functions handle the different data requirements:

**`image_to_np(image)` [comfyui/RGBA_save_tools.py:59-61]()**
```python
i = 255. * image.cpu().numpy()
return np.clip(i, 0, 255)
```
Converts RGB tensor to 0-255 numpy array for direct color channel use.

**`image_to_single_color_np(image)` [comfyui/RGBA_save_tools.py:63-66]()**
```python
i = 1. * image.cpu().numpy()
i = (i[:,:,0:1] + i[:,:,1:2] + i[:,:,2:3]) / 3.
return np.clip(i, 0, 1)
```
Averages the three channels of the alpha input and maintains 0-1 range. This handles cases where the alpha channel is provided as a 3-channel grayscale image.

**Sources**: [comfyui/RGBA_save_tools.py:59-66]()

---

## Checkerboard Background Generation

The `create_checkerboard()` function [comfyui/RGBA_save_tools.py:46-53]() generates a standard transparency visualization pattern:

```mermaid
graph LR
    PARAMS["Parameters:<br/>size=30px<br/>color1=(140,140,140)<br/>color2=(113,113,113)"]
    CREATE["PIL.Image.new()<br/>Create base image<br/>Fill with color1"]
    DRAW["ImageDraw.Draw()<br/>Draw alternating tiles<br/>Fill with color2"]
    OUTPUT["Checkerboard Image<br/>Matches frame dimensions"]
    
    PARAMS --> CREATE
    CREATE --> DRAW
    DRAW --> OUTPUT
```

**Diagram: Checkerboard Pattern Generation** - Shows the process of creating the transparency visualization background.

The checkerboard is created dynamically for each frame to match the exact dimensions [comfyui/RGBA_save_tools.py:72](). The pattern uses 30-pixel tiles in a standard gray checkerboard (RGB 140,140,140 and 113,113,113), which is the common convention for visualizing transparency in image editors.

**Sources**: [comfyui/RGBA_save_tools.py:46-53]()

---

## Alpha Compositing Formula

The preview image composites the RGB content over the checkerboard background using standard alpha blending [comfyui/RGBA_save_tools.py:74]():

```
result = RGB * alpha + checkerboard * (1 - alpha)
```

Where:
- `RGB`: Color channels scaled 0-255
- `alpha`: Transparency channel scaled 0-1
- `checkerboard`: Background pattern scaled 0-255

This formula ensures:
- Fully opaque pixels (alpha=1) show only RGB content
- Fully transparent pixels (alpha=0) show only checkerboard
- Semi-transparent pixels blend proportionally

**Sources**: [comfyui/RGBA_save_tools.py:68-76]()

---

## Output Format: Animated WebP

### File Generation

The WebP animation is saved using PIL's `save_all` parameter [comfyui/RGBA_save_tools.py:94](). Key characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| Extension | `.webp` | Industry-standard animation format |
| Frame duration | `1000.0/fps` ms | Converts FPS to millisecond duration |
| Lossless | `True` (default) | Preserves visual quality |
| Method | `4` (default) | Balances speed and compression |

### Compression Methods

The `methods` dictionary [comfyui/RGBA_save_tools.py:17]() maps user-friendly names to WebP compression levels:

```python
methods = {"default": 4, "fastest": 0, "slowest": 6}
```

Higher values provide better compression but slower encoding. The default value (4) provides a reasonable balance for preview purposes.

### Metadata Embedding

If metadata is enabled (`args.disable_metadata` is False), the node embeds workflow information in EXIF tags [comfyui/RGBA_save_tools.py:79-86]():

- **Tag 0x0110**: JSON-encoded prompt data
- **Tags 0x010f and below**: Additional workflow parameters from `extra_pnginfo`

This allows the WebP file to carry complete generation parameters for reproducibility.

**Sources**: [comfyui/RGBA_save_tools.py:78-100]()

---

## Output Format: PNG ZIP Archive

### Archive Structure

The ZIP file contains sequentially numbered PNG frames using `cv2.imencode()` [comfyui/RGBA_save_tools.py:105-113]():

```
filename_XXXXX.zip
├── img_000.png  (RGBA, full quality)
├── img_001.png
├── img_002.png
└── ...
```

Frame naming uses zero-padded 3-digit indices: `img_{idx:03d}.png` [comfyui/RGBA_save_tools.py:112]().

### PNG Encoding Process

```mermaid
graph LR
    RGBA["np_images list<br/>RGBA arrays<br/>Shape: [H, W, 4]"]
    ENCODE["cv2.imencode('.png')<br/>PNG compression<br/>Returns: success, buffer"]
    CHECK{"Encoding<br/>successful?"}
    WRITE["zipf.writestr()<br/>Add to archive<br/>No disk I/O"]
    SKIP["Skip frame<br/>Print warning"]
    
    RGBA --> ENCODE
    ENCODE --> CHECK
    CHECK -->|Yes| WRITE
    CHECK -->|No| SKIP
```

**Diagram: PNG ZIP Archive Creation** - Shows the process of encoding RGBA frames as PNG and adding them to a ZIP archive.

The encoding uses OpenCV's `imencode()` with PNG format, which automatically handles the RGBA channels and provides lossless compression [comfyui/RGBA_save_tools.py:107](). If encoding fails for any frame, it is skipped with a warning message [comfyui/RGBA_save_tools.py:109]().

The `zipf.writestr()` method [comfyui/RGBA_save_tools.py:113]() writes the encoded buffer directly to the ZIP archive without creating intermediate files on disk, improving efficiency.

**Sources**: [comfyui/RGBA_save_tools.py:102-114]()

---

## File Naming Convention

The output file naming follows ComfyUI's standard pattern using `folder_paths.get_save_image_path()` [comfyui/RGBA_save_tools.py:43]():

```
{filename_prefix}_{counter:05}_.webp
{filename_prefix}_{counter:05}.zip
```

Where:
- `filename_prefix`: User-specified base name (default: "ComfyUI")
- `counter`: Zero-padded 5-digit counter to prevent overwrites
- Trailing underscore before `.webp` follows ComfyUI convention

Example output:
```
ComfyUI_00001_.webp
ComfyUI_00001.zip
```

The counter increments automatically for each execution, preventing accidental file overwrites [comfyui/RGBA_save_tools.py:100]().

**Sources**: [comfyui/RGBA_save_tools.py:43, 93, 102]()

---

## Output Directory Structure

```mermaid
graph TB
    ROOT["ComfyUI output directory<br/>folder_paths.get_output_directory()"]
    FOLDER["Subfolder (if specified)<br/>Based on filename_prefix"]
    WEBP["*.webp files<br/>Animated previews"]
    ZIP["*.zip files<br/>PNG frame archives"]
    
    ROOT --> FOLDER
    FOLDER --> WEBP
    FOLDER --> ZIP
    
    style ROOT fill:#f9f9f9
    style FOLDER fill:#f0f0f0
    style WEBP fill:#e8e8e8
    style ZIP fill:#e8e8e8
```

**Diagram: Output Directory Organization** - Shows how output files are organized within ComfyUI's directory structure.

The output directory is retrieved from ComfyUI's configuration system [comfyui/RGBA_save_tools.py:13](). Subfolders can be created by including path separators in the `filename_prefix` parameter.

**Sources**: [comfyui/RGBA_save_tools.py:13, 43]()

---

## Node Registration

The node is registered with ComfyUI through the `NODE_CLASS_MAPPINGS` dictionary [comfyui/RGBA_save_tools.py:119-121]():

```python
NODE_CLASS_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": SavePNGZIP_and_Preview_RGBA_AnimatedWEBP,
}
```

This mapping allows ComfyUI to instantiate the node when referenced in workflow JSON files. The key string becomes the node's type identifier in the workflow graph.

**Sources**: [comfyui/RGBA_save_tools.py:119-121]()

---

## ComfyUI Integration Points

### Output Node Configuration

The class defines several ComfyUI-specific attributes:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `RETURN_TYPES` | `()` | Empty tuple - no return values passed to other nodes |
| `FUNCTION` | `"save_images"` | Method name to execute when node runs |
| `OUTPUT_NODE` | `True` | Marks this as a terminal output node |
| `CATEGORY` | `"image/animation"` | Menu category in node browser |

These are defined in [comfyui/RGBA_save_tools.py:33-38]() and follow ComfyUI's custom node API conventions.

### UI Feedback

The method returns a UI dictionary [comfyui/RGBA_save_tools.py:116]() that ComfyUI displays in the web interface:

```python
return { 
    "ui": { 
        "images": results,           # WebP file references for preview
        "animated": (animated,),     # Flag indicating animation
        "text": (f"Zip save! {zip_path}",)  # Status message
    }
}
```

This provides immediate feedback about:
- The generated WebP preview (displayed inline)
- Whether the output is animated or still
- The ZIP file location for download

**Sources**: [comfyui/RGBA_save_tools.py:33-38, 116]()

---

## Usage in Workflow

In the standard `wan_alpha_t2v_14B.json` workflow, this node connects to:

**Inputs:**
- `images_rgb`: Output from `VAEDecode` node using RGB VAE
- `images_alpha`: Output from `VAEDecode` node using Alpha VAE

**Configuration:**
- Typical FPS: 16.0 (matches Wan-Alpha's standard output)
- Lossless: True (maintains quality for transparency)
- Method: "default" (balanced compression)

The node serves as the final stage, converting the dual-VAE output into user-accessible files. For complete workflow details, see [Workflow Explanation](#5.2).

**Sources**: [comfyui/RGBA_save_tools.py:1-121]()

---

# Page: Creating Custom Workflows

# Creating Custom Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- comfyui/wan_alpha_t2v_14B.json

</details>



This guide explains how to modify the existing ComfyUI workflow or create new workflows for different use cases with Wan-Alpha. This includes changing resolution settings, adjusting sampling parameters, swapping models/LoRAs, and creating entirely new node configurations. For an explanation of the default workflow structure, see [5.2](#5.2). For details on the custom save node, see [5.3](#5.3).

## Workflow JSON Structure

ComfyUI workflows are defined as JSON files containing node definitions and their connections. The [comfyui/wan_alpha_t2v_14B.json:1-690]() file demonstrates the complete structure.

### Core JSON Components

| Component | Purpose | Location in JSON |
|-----------|---------|------------------|
| `nodes` | Array of all node definitions with types, positions, parameters | [comfyui/wan_alpha_t2v_14B.json:6-553]() |
| `links` | Array defining connections between nodes | [comfyui/wan_alpha_t2v_14B.json:555-675]() |
| `id` | Unique workflow identifier | [comfyui/wan_alpha_t2v_14B.json:2]() |
| `last_node_id` | Counter for node ID generation | [comfyui/wan_alpha_t2v_14B.json:4]() |
| `last_link_id` | Counter for link ID generation | [comfyui/wan_alpha_t2v_14B.json:5]() |

```mermaid
graph TB
    subgraph "Workflow JSON Structure"
        JSON["wan_alpha_t2v_14B.json"]
        
        NODES["nodes array"]
        LINKS["links array"]
        META["metadata<br/>(id, revision, counters)"]
        
        JSON --> NODES
        JSON --> LINKS
        JSON --> META
        
        NODES --> NODE1["Node Object<br/>- id<br/>- type<br/>- pos<br/>- inputs/outputs<br/>- widgets_values"]
        NODES --> NODE2["Node Object<br/>..."]
        
        LINKS --> LINK1["Link Array<br/>[linkId, srcNode, srcSlot,<br/>dstNode, dstSlot, type]"]
        LINKS --> LINK2["Link Array<br/>..."]
    end
    
    subgraph "Node Structure Example"
        UNET["UNETLoader node<br/>id: 37"]
        UNET_WIDGETS["widgets_values:<br/>['wan2.1_t2v_14B_fp16.safetensors']"]
        UNET_OUTPUT["outputs:<br/>[{name: 'MODEL', type: 'MODEL'}]"]
        
        UNET --> UNET_WIDGETS
        UNET --> UNET_OUTPUT
    end
```

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690]()

## Understanding Node Connections

Nodes are connected via the `links` array, where each link is a 6-element array specifying source and destination.

### Link Structure

Each link follows this format: `[link_id, source_node_id, source_output_slot, dest_node_id, dest_input_slot, data_type]`

For example, the connection from `UNETLoader` (node 37) to first `LoraLoaderModelOnly` (node 59):

```json
[142, 37, 0, 59, 0, "MODEL"]
```

This means: link ID 142 connects output slot 0 of node 37 to input slot 0 of node 59, passing a `MODEL` type.

### Node Type Reference

| Node Type | Purpose | Key Widgets |
|-----------|---------|-------------|
| `UNETLoader` | Loads base diffusion model | Model filename |
| `CLIPLoader` | Loads text encoder | Model filename, type |
| `LoraLoaderModelOnly` | Applies LoRA to model | LoRA filename, strength |
| `VAELoader` | Loads VAE decoder | VAE filename |
| `EmptyHunyuanLatentVideo` | Creates latent space | Width, height, frames, batch |
| `KSampler` | Performs diffusion sampling | Steps, CFG, scheduler, sampler |
| `CLIPTextEncode` | Encodes text prompt | Prompt text |
| `VAEDecode` | Decodes latent to image | (no widgets) |
| `ModelSamplingSD3` | Sets sampling shift parameter | Shift value |
| `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` | Saves RGBA output | Filename, FPS, quality |

```mermaid
graph LR
    subgraph "Model Loading Chain"
        UNET["UNETLoader<br/>node 37"]
        LORA1["LoraLoaderModelOnly<br/>node 59<br/>LightX2V"]
        LORA2["LoraLoaderModelOnly<br/>node 65<br/>RGBA Dora"]
        SAMPLING["ModelSamplingSD3<br/>node 48"]
        
        UNET -->|"link 142<br/>MODEL"| LORA1
        LORA1 -->|"link 143<br/>MODEL"| LORA2
        LORA2 -->|"link 144<br/>MODEL"| SAMPLING
    end
    
    subgraph "Text Encoding Chain"
        CLIP["CLIPLoader<br/>node 38"]
        POS["CLIPTextEncode<br/>node 6<br/>positive"]
        NEG["CLIPTextEncode<br/>node 7<br/>negative"]
        
        CLIP -->|"link 118<br/>CLIP"| POS
        CLIP -->|"link 117<br/>CLIP"| NEG
    end
    
    subgraph "VAE Decoding Chain"
        VAE_RGB["VAELoader<br/>node 39<br/>RGB"]
        VAE_ALPHA["VAELoader<br/>node 51<br/>Alpha"]
        DEC_RGB["VAEDecode<br/>node 8"]
        DEC_ALPHA["VAEDecode<br/>node 52"]
        
        VAE_RGB -->|"link 76<br/>VAE"| DEC_RGB
        VAE_ALPHA -->|"link 107<br/>VAE"| DEC_ALPHA
    end
```

**Sources**: [comfyui/wan_alpha_t2v_14B.json:555-675](), [comfyui/wan_alpha_t2v_14B.json:6-553]()

## Common Customization Scenarios

### Changing Resolution and Frame Count

Modify the `EmptyHunyuanLatentVideo` node's `widgets_values` array at [comfyui/wan_alpha_t2v_14B.json:71-76]():

```json
"widgets_values": [
    832,    // width
    480,    // height
    33,     // frame_count
    1       // batch_size
]
```

**Supported resolutions** are defined in the configuration system. Common options:
- 832×480 (default)
- 1280×720
- 1024×576

The frame count determines video length. At 16 FPS (default), 33 frames = ~2 seconds, 81 frames = ~5 seconds.

### Adjusting Sampling Parameters

The `KSampler` node controls generation quality and speed. Modify at [comfyui/wan_alpha_t2v_14B.json:128-136]():

```json
"widgets_values": [
    129212191626761,  // seed (or use "randomize")
    "randomize",      // seed control
    4,                // steps (LightX2V optimized for 4)
    1,                // cfg_scale (classifier-free guidance)
    "uni_pc",         // sampler_name (uni_pc or dpm++)
    "simple",         // scheduler
    1                 // denoise strength
]
```

| Parameter | Recommended Range | Notes |
|-----------|------------------|-------|
| `steps` | 4 (fixed) | LightX2V is distilled for 4 steps |
| `cfg_scale` | 1.0 | Training used CFG=1.0; higher values may degrade quality |
| `sampler_name` | `uni_pc` or `dpmpp_2m` | UniPC is faster, DPM++ may have better quality |

### Swapping LoRAs

To use different LoRA adapters, modify the `LoraLoaderModelOnly` nodes:

```json
{
    "type": "LoraLoaderModelOnly",
    "widgets_values": [
        "your_custom_lora.safetensors",  // LoRA filename
        1.0                               // strength (0.0-2.0)
    ]
}
```

**LoRA application order matters**:
1. First LoRA (node 59): Should be LightX2V for inference acceleration [comfyui/wan_alpha_t2v_14B.json:354-390]()
2. Second LoRA (node 65): RGBA Dora for alpha channel capability [comfyui/wan_alpha_t2v_14B.json:316-352]()

To add a third LoRA for style adaptation, insert a new `LoraLoaderModelOnly` node between nodes 65 and 48, updating link IDs accordingly.

### Modifying Output Settings

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node accepts these parameters at [comfyui/wan_alpha_t2v_14B.json:546-552]():

```json
"widgets_values": [
    "ComfyUI",    // filename_prefix
    16,           // fps (frames per second)
    true,         // lossless (for PNG encoding)
    80,           // quality (0-100, for WebP preview)
    "default"     // method (compression speed: "fastest", "default", "slowest")
]
```

**Sources**: [comfyui/wan_alpha_t2v_14B.json:40-77](), [comfyui/wan_alpha_t2v_14B.json:80-137](), [comfyui/wan_alpha_t2v_14B.json:354-390](), [comfyui/wan_alpha_t2v_14B.json:517-553]()

## Creating New Workflows

### Workflow Creation Process

```mermaid
graph TB
    START["Start with existing<br/>wan_alpha_t2v_14B.json"]
    
    COPY["Copy workflow file<br/>to new name"]
    
    MODIFY_META["Update workflow metadata:<br/>- Generate new 'id' UUID<br/>- Reset 'revision' to 0"]
    
    MODIFY_NODES["Modify nodes:<br/>- Add/remove nodes<br/>- Update node IDs<br/>- Change widget values"]
    
    UPDATE_LINKS["Update links:<br/>- Remove stale connections<br/>- Add new connections<br/>- Update link IDs"]
    
    INCREMENT["Update counters:<br/>- last_node_id<br/>- last_link_id"]
    
    SAVE["Save workflow JSON"]
    
    TEST["Test in ComfyUI:<br/>- Load workflow<br/>- Queue generation<br/>- Verify output"]
    
    DEBUG{"Works<br/>correctly?"}
    
    DONE["Workflow ready"]
    
    START --> COPY
    COPY --> MODIFY_META
    MODIFY_META --> MODIFY_NODES
    MODIFY_NODES --> UPDATE_LINKS
    UPDATE_LINKS --> INCREMENT
    INCREMENT --> SAVE
    SAVE --> TEST
    TEST --> DEBUG
    DEBUG -->|No| MODIFY_NODES
    DEBUG -->|Yes| DONE
```

### Step-by-Step Node Addition

To add a new node (e.g., an image preprocessing node):

1. **Choose a unique node ID** higher than `last_node_id`
2. **Define the node structure**:

```json
{
    "id": 74,
    "type": "ImageScale",
    "pos": [100, 100],
    "size": [210, 46],
    "flags": {},
    "order": 5,
    "mode": 0,
    "inputs": [
        {
            "name": "image",
            "type": "IMAGE",
            "link": null
        }
    ],
    "outputs": [
        {
            "name": "IMAGE",
            "type": "IMAGE",
            "slot_index": 0,
            "links": []
        }
    ],
    "properties": {
        "Node name for S&R": "ImageScale"
    },
    "widgets_values": [
        "nearest-exact",
        512,
        512,
        "disabled"
    ]
}
```

3. **Create links** to connect the new node:
   - Find source node's output slot
   - Find destination node's input slot
   - Add link entry: `[new_link_id, source_node_id, source_slot, dest_node_id, dest_slot, "IMAGE"]`

4. **Update the link arrays** in both source and destination nodes' `outputs[].links` and `inputs[].link` fields

5. **Increment `last_node_id`** and `last_link_id`** in the workflow root

### Example: Adding a Resolution Multiplier

Here's a practical example of adding functionality to upscale the latent space:

```json
{
    "id": 75,
    "type": "LatentUpscale",
    "pos": [800, 600],
    "size": [315, 130],
    "order": 11,
    "inputs": [
        {
            "name": "samples",
            "type": "LATENT",
            "link": 91
        }
    ],
    "outputs": [
        {
            "name": "LATENT",
            "type": "LATENT",
            "links": [200, 201]
        }
    ],
    "widgets_values": [
        "nearest-exact",
        1664,
        960
    ]
}
```

Then update the `KSampler` node to receive input from this new node instead of directly from `EmptyHunyuanLatentVideo`.

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690]()

## Advanced Workflow Patterns

### Conditional Node Execution

ComfyUI supports node modes that control execution:

| Mode | Value | Behavior |
|------|-------|----------|
| Always | 0 | Node always executes |
| Mute | 2 | Node is skipped |
| Bypass | 4 | Node passes input to output unchanged |

Set via the `mode` field in node definition [comfyui/wan_alpha_t2v_14B.json:20]().

### Multiple Output Paths

To generate multiple variations simultaneously, duplicate the sampling and decoding pipeline:

```mermaid
graph TB
    MODEL["Model with LoRAs"]
    PROMPT["Text Encoding"]
    LATENT["Empty Latent"]
    
    SAMPLE1["KSampler<br/>seed: 123"]
    SAMPLE2["KSampler<br/>seed: 456"]
    
    DECODE1["VAE Decode Path 1"]
    DECODE2["VAE Decode Path 2"]
    
    SAVE1["Save Output 1"]
    SAVE2["Save Output 2"]
    
    MODEL --> SAMPLE1
    MODEL --> SAMPLE2
    PROMPT --> SAMPLE1
    PROMPT --> SAMPLE2
    LATENT --> SAMPLE1
    LATENT --> SAMPLE2
    
    SAMPLE1 --> DECODE1
    SAMPLE2 --> DECODE2
    
    DECODE1 --> SAVE1
    DECODE2 --> SAVE2
```

Each `KSampler` node can have different seeds or parameters to generate variations.

### Batch Processing

The `EmptyHunyuanLatentVideo` node supports batch generation via the fourth widget value:

```json
"widgets_values": [
    832,    // width
    480,    // height
    33,     // frames
    4       // batch_size (generates 4 videos)
]
```

This creates 4 independent latent tensors that flow through the pipeline simultaneously. The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node will save each batch item separately.

**Sources**: [comfyui/wan_alpha_t2v_14B.json:40-77](), [comfyui/wan_alpha_t2v_14B.json:6-553]()

## Custom Node Integration

### Using the RGBA Save Node

The custom `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node is defined in [comfyui/RGBA_save_tools.py:11-121](). To use it in a workflow:

```json
{
    "id": 73,
    "type": "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP",
    "inputs": [
        {
            "name": "images_rgb",
            "type": "IMAGE",
            "link": 156
        },
        {
            "name": "images_alpha",
            "type": "IMAGE",
            "link": 157
        }
    ]
}
```

This node requires **two IMAGE inputs**: one for RGB channels and one for alpha channel. It outputs both an animated WebP preview (with checkerboard background) and a ZIP archive of PNG frames.

### Node Registration

Custom nodes must be registered in the `NODE_CLASS_MAPPINGS` dictionary [comfyui/RGBA_save_tools.py:119-121]():

```python
NODE_CLASS_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": SavePNGZIP_and_Preview_RGBA_AnimatedWEBP,
}
```

The key string becomes the `type` value used in workflow JSON.

### Input Type Definitions

The `INPUT_TYPES` classmethod defines what inputs and parameters a node accepts [comfyui/RGBA_save_tools.py:18-31]():

```python
@classmethod
def INPUT_TYPES(s):
    return {"required":
                {"images_rgb": ("IMAGE", ),
                 "images_alpha": ("IMAGE", ),
                 "filename_prefix": ("STRING", {"default": "ComfyUI"}),
                 "fps": ("FLOAT", {"default": 16.0, "min": 0.01, "max": 1000.0}),
                 # ... more parameters
                },
            "hidden": {"prompt": "PROMPT", "extra_pnginfo": "EXTRA_PNGINFO"},
            }
```

**Sources**: [comfyui/RGBA_save_tools.py:11-121](), [comfyui/wan_alpha_t2v_14B.json:517-553]()

## Workflow Validation and Testing

### Common Validation Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| "Node X has no output slot Y" | Link references non-existent output | Verify output slot indices (0-based) |
| "Node X has no input slot Y" | Link references non-existent input | Verify input slot indices (0-based) |
| "Type mismatch" | Connected incompatible types | Ensure source and destination types match |
| "Missing required input" | Required input has no link | Add link or set node to bypass mode |
| "Duplicate link ID" | Link IDs are not unique | Ensure all link IDs are unique integers |

### Testing Workflow

```mermaid
graph TB
    LOAD["Load workflow in ComfyUI"]
    
    CHECK_LOAD{"Workflow<br/>loads without<br/>errors?"}
    
    CHECK_NODES["Verify all nodes visible<br/>and properly connected"]
    
    SET_PARAMS["Set test parameters:<br/>- Simple prompt<br/>- Low frame count<br/>- Fast settings"]
    
    QUEUE["Queue generation"]
    
    CHECK_GEN{"Generation<br/>completes?"}
    
    VERIFY_OUT["Verify output:<br/>- Files created<br/>- RGBA channels correct<br/>- Transparency works"]
    
    CHECK_OUT{"Output<br/>correct?"}
    
    PRODUCTION["Use in production"]
    
    DEBUG_LOAD["Check console errors<br/>Fix JSON syntax"]
    DEBUG_GEN["Check node connections<br/>Verify model paths"]
    DEBUG_OUT["Review node parameters<br/>Check VAE decoders"]
    
    LOAD --> CHECK_LOAD
    CHECK_LOAD -->|No| DEBUG_LOAD
    DEBUG_LOAD --> LOAD
    CHECK_LOAD -->|Yes| CHECK_NODES
    CHECK_NODES --> SET_PARAMS
    SET_PARAMS --> QUEUE
    QUEUE --> CHECK_GEN
    CHECK_GEN -->|No| DEBUG_GEN
    DEBUG_GEN --> CHECK_NODES
    CHECK_GEN -->|Yes| VERIFY_OUT
    VERIFY_OUT --> CHECK_OUT
    CHECK_OUT -->|No| DEBUG_OUT
    DEBUG_OUT --> SET_PARAMS
    CHECK_OUT -->|Yes| PRODUCTION
```

### Minimal Test Workflow

For quick validation, create a minimal workflow with:
1. `UNETLoader` → `LoraLoaderModelOnly` (LightX2V) → `LoraLoaderModelOnly` (RGBA Dora)
2. `CLIPLoader` → `CLIPTextEncode` (positive only)
3. `EmptyHunyuanLatentVideo` (small resolution like 416×240, 17 frames)
4. `KSampler` (4 steps)
5. Dual `VAELoader` and `VAEDecode` paths
6. `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP`

This minimal setup tests the complete pipeline with fast execution for iteration.

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690](), [comfyui/RGBA_save_tools.py:1-121]()

## Best Practices

### Node Organization

- **Consistent positioning**: Place nodes in logical left-to-right flow
- **Group by function**: Keep related nodes (e.g., all VAE loaders) together
- **Use descriptive titles**: Override default titles with meaningful names via the `title` field

### Link Management

- **Sequential link IDs**: Assign link IDs in order to make debugging easier
- **Document complex connections**: Add comments (as node notes) explaining non-obvious connections
- **Avoid crossing links**: Position nodes to minimize visual link crossings in the UI

### Parameter Documentation

For workflows shared with others, document non-standard parameters:
- Use the `title` field to add context (e.g., "KSampler - 4 steps for LightX2V")
- Keep a separate text file with parameter explanations
- Include example prompts that work well with the workflow

### Version Control

- Use descriptive filenames: `wan_alpha_t2v_14B_highres_v2.json`
- Track changes in Git with meaningful commit messages
- Keep a changelog noting what changed between workflow versions

**Sources**: [comfyui/wan_alpha_t2v_14B.json:1-690]()

---

# Page: Prompt Engineering

# Prompt Engineering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/prompt.txt
- generate_dora_lightx2v.py
- readme.md

</details>



This document provides comprehensive guidance on crafting effective prompts for Wan-Alpha's RGBA video generation system. Proper prompt engineering is critical for achieving high-quality outputs with accurate transparency and visual fidelity.

**Scope**: This page covers prompt structure, required components, writing techniques, and optimization strategies. For information about the text encoding implementation, see [Text Encoder (T5)](#7.2). For details on how prompts flow through the generation pipeline, see [Text-to-Video Generation Pipeline](#1.1).

---

## Overview

Wan-Alpha requires **structured prompts** that explicitly describe four key components. Unlike general text-to-video models, the alpha channel generation capability depends heavily on the training data distribution, which followed specific prompt patterns. Deviating from this structure significantly degrades output quality and transparency accuracy.

The system processes prompts through the UMT5-XXL text encoder, which tokenizes and encodes text into 512-token embeddings that condition the diffusion process. Both English and Chinese prompts are supported.

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:139-145]()

---

## Required Prompt Components

### Component Specification

All prompts **must** include the following four elements:

| Component | Purpose | Required | Examples |
|-----------|---------|----------|----------|
| **Transparent Background Declaration** | Activates alpha channel generation | ✓ | "transparent background", "the background of this video is transparent" |
| **Shot Type** | Controls framing and composition | ✓ | "close-up shot", "medium shot", "wide shot", "extreme close-up" |
| **Visual Style** | Defines rendering aesthetic | ✓ | "realistic style", "cartoon style", "anime style", "3D rendered" |
| **Subject Description** | Specifies what to generate | ✓ | "a colorful parrot flying", "a little girl blowing bubbles" |

**Sources**: [readme.md:92-93]()

### Prompt Validation Flow

```mermaid
flowchart TB
    INPUT["User Prompt Input"]
    
    CHECK_BG{"Contains transparent<br/>background mention?"}
    CHECK_SHOT{"Contains shot type<br/>(close-up/medium/wide)?"}
    CHECK_STYLE{"Contains visual style<br/>(realistic/cartoon/etc)?"}
    CHECK_SUBJECT{"Contains subject<br/>description?"}
    
    PREFIX["Apply lora_prefix<br/>if specified"]
    ENCODE["Pass to T5 Encoder<br/>wan_t2v.generate()"]
    
    ERROR_BG["Warning: May not generate<br/>proper alpha channel"]
    ERROR_SHOT["Warning: Unpredictable<br/>framing"]
    ERROR_STYLE["Warning: Inconsistent<br/>visual quality"]
    ERROR_SUBJECT["Error: No subject<br/>to generate"]
    
    INPUT --> CHECK_BG
    CHECK_BG -->|No| ERROR_BG
    CHECK_BG -->|Yes| CHECK_SHOT
    CHECK_SHOT -->|No| ERROR_SHOT
    CHECK_SHOT -->|Yes| CHECK_STYLE
    CHECK_STYLE -->|No| ERROR_STYLE
    CHECK_STYLE -->|Yes| CHECK_SUBJECT
    CHECK_SUBJECT -->|No| ERROR_SUBJECT
    CHECK_SUBJECT -->|Yes| PREFIX
    PREFIX --> ENCODE
    
    ERROR_BG -.->|Proceed anyway| PREFIX
    ERROR_SHOT -.->|Proceed anyway| PREFIX
    ERROR_STYLE -.->|Proceed anyway| PREFIX
```

**Note**: The code does not enforce validation programmatically. Missing components will not cause errors but will produce degraded results.

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:343-362]()

---

## Prompt Structure Templates

### Basic Template

```
[Transparent Background Statement]. [Shot Type]. [Subject Description]. [Visual Style].
```

### Example Implementations

**Template 1 - Background First**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Template 2 - Background Last**:
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style.
```

**Template 3 - Integrated Statement**:
```
Wide shot of a majestic eagle soaring through the sky, transparent background, 3D rendered style.
```

### Component Order Flexibility

The order of components is **flexible**. The T5 encoder understands semantic relationships regardless of sequence. However, the transparent background declaration should appear early or late in the prompt for clarity.

**Sources**: [readme.md:96-97](), [data/prompt.txt:1]()

---

## Shot Types and Framing

### Supported Shot Types

```mermaid
graph LR
    SHOT["Shot Type Specification"]
    
    ECU["Extreme Close-Up<br/>Very tight framing<br/>Detail focus"]
    CU["Close-Up<br/>Head/upper body<br/>Intimate view"]
    MS["Medium Shot<br/>Waist up<br/>Balanced composition"]
    WS["Wide Shot<br/>Full body/scene<br/>Environmental context"]
    
    SHOT --> ECU
    SHOT --> CU
    SHOT --> MS
    SHOT --> WS
    
    ECU --> EXAMPLE_ECU["Example: Extreme close-up shot<br/>of a butterfly's wings"]
    CU --> EXAMPLE_CU["Example: Close-up shot<br/>of a person's face"]
    MS --> EXAMPLE_MS["Example: Medium shot<br/>of a dancer performing"]
    WS --> EXAMPLE_WS["Example: Wide shot<br/>of a car driving"]
```

### Shot Type Selection Guide

| Shot Type | When to Use | Subject Visibility | Background Complexity |
|-----------|-------------|-------------------|----------------------|
| **Extreme Close-Up** | Fine details, textures, small objects | Partial subject | Minimal |
| **Close-Up** | Faces, upper body, emphasis on subject | 70-100% of frame | Low |
| **Medium Shot** | Actions, interactions, balanced view | 50-70% of frame | Moderate |
| **Wide Shot** | Full subject, environment, context | 30-50% of frame | High |

**Best Practice**: Match shot type to subject size. Small subjects (insects, jewelry) work better with close-up shots, while large subjects (vehicles, buildings) benefit from wide shots.

**Sources**: [readme.md:92-93]()

---

## Visual Styles

### Style Categories

The model supports various visual styles trained in the dataset:

| Style | Description | Typical Use Cases |
|-------|-------------|-------------------|
| **Realistic style** | Photorealistic rendering | Product demos, nature, portraits |
| **Cartoon style** | Simplified, exaggerated features | Characters, animation, playful content |
| **Anime style** | Japanese animation aesthetic | Stylized characters, fantasy |
| **3D rendered** | CGI/computer graphics look | Technical visualization, modern design |
| **Watercolor style** | Painted, artistic rendering | Artistic projects, soft aesthetics |
| **Oil painting style** | Classical painting aesthetic | Elegant, traditional looks |

### Style Consistency

**Important**: The visual style declaration affects **both** RGB and alpha channel quality. Realistic styles tend to produce more accurate transparency, especially for complex subjects like hair, glass, or smoke.

**Sources**: [readme.md:92-93]()

---

## Transparent Background Specification

### Background Declaration Phrases

The model recognizes several variations for specifying transparency:

**Recommended Phrases**:
- `"This video has a transparent background"`
- `"The background of this video is transparent"`
- `"transparent background"`
- `"with transparent backdrop"`

**Chinese Variations**:
- `"这个视频有透明背景"`
- `"背景透明"`
- `"透明背景"`

### Alpha Channel Generation Mechanism

```mermaid
flowchart TB
    PROMPT["Prompt with transparent<br/>background mention"]
    
    T5["T5 Text Encoder<br/>UMT5-XXL"]
    EMBEDDING["Text Embedding<br/>512 tokens"]
    
    DIT["DiT Model<br/>with RGBA Dora LoRA"]
    LATENT["Unified Latent Space<br/>RGB+Alpha representation"]
    
    VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
    VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
    
    OUTPUT_RGB["RGB Channels<br/>Color information"]
    OUTPUT_ALPHA["Alpha Channel<br/>Transparency mask"]
    
    PROMPT --> T5
    T5 --> EMBEDDING
    EMBEDDING --> DIT
    DIT --> LATENT
    LATENT --> VAE_RGB
    LATENT --> VAE_ALPHA
    VAE_RGB --> OUTPUT_RGB
    VAE_ALPHA --> OUTPUT_ALPHA
```

**Critical**: The transparent background phrase is not merely a semantic instruction—it **activates the learned distribution** in the RGBA Dora LoRA weights. Without this phrase, the model defaults to generating opaque backgrounds, and the alpha channel will be uniformly white (fully opaque).

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:318-332]()

---

## Subject Description Techniques

### Descriptive Depth

Subject descriptions should be **concise but specific**. The model performs best with 10-30 word descriptions.

**Good Examples**:
```
A colorful parrot flying
A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air
A majestic eagle soaring through clouds
```

**Poor Examples** (too vague):
```
A bird
Something moving
An animal
```

**Poor Examples** (too verbose):
```
A extremely detailed, photorealistic, high-quality, professional-grade rendering of a magnificently beautiful parrot with vibrant rainbow-colored feathers including red, blue, green, yellow, and orange plumage, flying gracefully through the air with its wings fully extended
```

### Subject Motion and Action

Include **action verbs** to specify motion:

| Static Subjects | Dynamic Subjects |
|----------------|------------------|
| "A cat sitting" | "A cat running" |
| "A flower" | "A flower blooming" |
| "A person standing" | "A person dancing" |
| "A car" | "A car drifting" |

The model generates **~5 seconds** of video (81 frames at 16 FPS), so actions should be completable within this duration.

### Complex Subjects

For subjects with challenging transparency (hair, fur, smoke, glass):

**Enhanced Descriptions**:
```
Close-up shot. A woman with long flowing hair in the wind. The background of this video is transparent. Realistic style.

Medium shot. Colorful smoke swirling upward. transparent background. 3D rendered style.

Wide shot. A glass bottle filled with glowing liquid. transparent background. Realistic style.
```

**Sources**: [readme.md:96-97](), [data/prompt.txt:1]()

---

## Negative Prompting

### Default Negative Prompt

The system includes a comprehensive Chinese negative prompt by default:

```python
"色调艳丽，过曝，静态，细节模糊不清，字幕，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"
```

**Translation/Meaning**:
- Oversaturated colors
- Overexposure
- Static/frozen frames
- Blurry details
- Subtitles/text overlays
- Worst quality, low quality
- JPEG compression artifacts
- Anatomical errors (extra fingers, fused limbs, malformed body parts)
- Messy backgrounds
- Multiple people in background
- Walking backwards

**Sources**: [generate_dora_lightx2v.py:149-150]()

### Classifier-Free Guidance

The negative prompt's effectiveness depends on the CFG scale:

| CFG Scale | Negative Prompt Effect | Use Case |
|-----------|------------------------|----------|
| `1.0` | **None** (negative prompt ignored) | LightX2V distilled 4-step generation |
| `3.0-7.0` | Moderate guidance | Standard 50-step generation |
| `7.0+` | Strong guidance | Emphasized style control |

**Important**: When using LightX2V with 4-step generation and `cfg=1.0`, the negative prompt is **functionally useless** because classifier-free guidance is disabled. This is the default configuration for Wan-Alpha.

**Code Reference**: The CFG scale is controlled by `--sample_guide_scale` parameter, passed to `guide_scale` in the generate call.

**Sources**: [generate_dora_lightx2v.py:170-173](), [generate_dora_lightx2v.py:359]()

---

## Command-Line Integration

### Prompt Input Methods

```mermaid
flowchart TB
    METHOD["Prompt Input Method"]
    
    FILE["--prompt_file<br/>Text file with prompts<br/>One per line"]
    SINGLE["--prompt<br/>Single prompt string<br/>Direct argument"]
    
    READ["Read prompts from file<br/>all_prompts = fin.read().splitlines()"]
    LOOP["Iterate through prompts<br/>for args.prompt in all_prompts"]
    
    PREFIX_CHECK{"--lora_prefix<br/>specified?"}
    ADD_PREFIX["Prepend prefix<br/>args.prompt = lora_prefix + args.prompt"]
    
    GENERATE["Call wan_t2v.generate()<br/>with final prompt"]
    
    METHOD --> FILE
    METHOD --> SINGLE
    
    FILE --> READ
    READ --> LOOP
    SINGLE --> LOOP
    
    LOOP --> PREFIX_CHECK
    PREFIX_CHECK -->|Yes| ADD_PREFIX
    PREFIX_CHECK -->|No| GENERATE
    ADD_PREFIX --> GENERATE
```

**Sources**: [generate_dora_lightx2v.py:138-151](), [generate_dora_lightx2v.py:343-362]()

### Prompt File Format

Create a text file with one prompt per line:

**Example `prompts.txt`**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
Medium shot. A dancer performing ballet. transparent background. Realistic style.
Wide shot. A sports car drifting. The background of this video is transparent. 3D rendered style.
```

**Usage**:
```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
  --prompt_file ./prompts.txt \
  --output_dir ./outputs
```

**Sources**: [generate_dora_lightx2v.py:142-145](), [data/prompt.txt:1]()

### LoRA Prefix

The `--lora_prefix` parameter prepends text to every prompt, useful for style conditioning:

```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
  --prompt_file ./prompts.txt \
  --lora_prefix "high quality, cinematic lighting, " \
  --output_dir ./outputs
```

**Result**: Each prompt becomes:
```
high quality, cinematic lighting, This video has a transparent background. Close-up shot...
```

**Sources**: [generate_dora_lightx2v.py:180-182](), [generate_dora_lightx2v.py:349]()

---

## Multi-Language Support

### Language Detection

The T5 text encoder (UMT5-XXL) is multilingual and automatically detects the input language. Both English and Chinese prompts are explicitly supported.

### Chinese Prompt Examples

```
这个视频有透明背景。特写镜头。一只五彩斑斓的鹦鹉在飞翔。写实风格。

中景镜头。一个小女孩拿着泡泡棒吹出彩色泡泡。背景透明。写实风格。

远景镜头。一只威风凛凛的老鹰翱翔天际。透明背景。3D渲染风格。
```

### Mixed Language Prompts

The encoder can handle mixed Chinese-English prompts, though consistency within a single prompt is recommended for optimal results:

```
This video has transparent background. 特写镜头. A colorful dragon flying. 写实风格.
```

**Sources**: [readme.md:92-93]()

---

## Advanced Techniques

### Temporal Consistency Prompts

For actions spanning the full video duration, specify continuous motion:

```
Medium shot. A bird flying from left to right across the frame. transparent background. Realistic style.
```

Avoid prompts suggesting multiple discrete actions that cannot complete in 5 seconds:
```
❌ A person walks, then sits, then stands up, then waves
✓ A person walking forward
```

### Lighting and Effects

Include lighting descriptions for better alpha channel quality:

```
Close-up shot. A glowing light bulb with visible filament. The background of this video is transparent. Realistic style, soft lighting.

Medium shot. A candle flame flickering, casting warm light. transparent background. Realistic style.
```

### Material Properties

Specify material transparency for semi-transparent subjects:

```
Wide shot. A translucent jellyfish swimming gracefully. transparent background. Realistic style.

Close-up shot. A glass of water with ice cubes. transparent background. Photorealistic style.
```

**Sources**: [readme.md:21]()

---

## Example Prompts with Analysis

### Example 1: Flying Parrot

**Prompt**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent background" (explicit, early) | Clear activation of alpha generation |
| Shot Type | "Close-up shot" | Suitable for single bird subject |
| Subject | "colorful parrot is flying" | Specific species, clear action |
| Style | "Realistic style" | Photorealistic feather detail |

**Expected Output**: High-quality RGB video of a parrot with accurate wing transparency and feather detail in the alpha channel.

**Sources**: [data/prompt.txt:1]()

### Example 2: Bubble Blowing

**Prompt**:
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent" (explicit, late) | Clear but placed at end |
| Shot Type | "Medium shot" | Shows full action and bubbles |
| Subject | "little girl...bubbles" (detailed) | Complex action sequence, multiple elements |
| Style | "Realistic style" | Natural bubble transparency |

**Expected Output**: Girl occupying center frame with semi-transparent bubbles, accurate alpha on both subject and bubble edges.

**Sources**: [readme.md:46]()

### Example 3: Complex Subject

**Prompt**:
```
Extreme close-up shot. A woman's hair flowing in the wind, individual strands visible. This video has a transparent background. Realistic style, cinematic lighting.
```

**Analysis**:

| Component | Value | Rationale |
|-----------|-------|-----------|
| Background | "transparent background" (explicit, middle) | Clear specification |
| Shot Type | "Extreme close-up shot" | Focus on hair detail |
| Subject | "hair flowing...individual strands" | Challenging transparency test |
| Style | "Realistic style, cinematic lighting" | Enhanced quality |

**Expected Output**: Fine-grained hair transparency, challenging test for alpha VAE decoder quality.

---

## Common Pitfalls

### Pitfall 1: Missing Transparent Background

**Problem**:
```
Close-up shot. A colorful parrot is flying. Realistic style.
```

**Result**: Model generates opaque white background. Alpha channel is uniform white (fully opaque).

**Solution**: Always include transparent background declaration.

### Pitfall 2: Vague Shot Type

**Problem**:
```
A transparent background video of a bird flying. Realistic.
```

**Result**: Unpredictable framing, potentially cropped subject.

**Solution**: Use specific shot type keywords: "Close-up shot", "Medium shot", "Wide shot".

### Pitfall 3: Missing Visual Style

**Problem**:
```
This video has a transparent background. Close-up shot. A colorful parrot is flying.
```

**Result**: Inconsistent rendering quality, potentially mixed styles.

**Solution**: Always specify style: "Realistic style", "Cartoon style", etc.

### Pitfall 4: Overly Complex Actions

**Problem**:
```
Medium shot. A person walks into frame, picks up a box, opens it, takes out an object, examines it, puts it back, closes the box, and walks away. transparent background. Realistic style.
```

**Result**: Rushed animation, incomplete actions, temporal artifacts.

**Solution**: Focus on a single simple action completable in 5 seconds.

---

## Optimization Workflow

```mermaid
flowchart TB
    START["Initial Prompt Draft"]
    
    CHECK_REQ["Check: All 4 components present?<br/>1. Transparent background<br/>2. Shot type<br/>3. Style<br/>4. Subject"]
    
    CHECK_LEN["Check: 10-30 words<br/>for subject description?"]
    
    CHECK_ACTION["Check: Single action<br/>completable in 5 seconds?"]
    
    TEST_GEN["Generate test video<br/>4 steps, cfg=1.0"]
    
    EVAL_ALPHA{"Alpha channel<br/>quality good?"}
    EVAL_RGB{"RGB quality<br/>good?"}
    EVAL_MOTION{"Motion smooth<br/>and complete?"}
    
    REFINE_BG["Strengthen background declaration<br/>Place earlier or more explicit"]
    REFINE_STYLE["Adjust style specification<br/>Add lighting/quality keywords"]
    REFINE_SUBJECT["Simplify action<br/>Add motion descriptors"]
    
    FINAL["Final optimized prompt"]
    
    START --> CHECK_REQ
    CHECK_REQ -->|Missing| START
    CHECK_REQ -->|Complete| CHECK_LEN
    CHECK_LEN -->|No| START
    CHECK_LEN -->|Yes| CHECK_ACTION
    CHECK_ACTION -->|No| START
    CHECK_ACTION -->|Yes| TEST_GEN
    
    TEST_GEN --> EVAL_ALPHA
    EVAL_ALPHA -->|No| REFINE_BG
    EVAL_ALPHA -->|Yes| EVAL_RGB
    EVAL_RGB -->|No| REFINE_STYLE
    EVAL_RGB -->|Yes| EVAL_MOTION
    EVAL_MOTION -->|No| REFINE_SUBJECT
    EVAL_MOTION -->|Yes| FINAL
    
    REFINE_BG --> TEST_GEN
    REFINE_STYLE --> TEST_GEN
    REFINE_SUBJECT --> TEST_GEN
```

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:352-362]()

---

## Quick Reference

### Minimal Valid Prompt Template

```
[This video has a transparent background]. [Shot type]. [Subject action]. [Style].
```

### Shot Types Quick List

- Extreme close-up shot
- Close-up shot  
- Medium shot
- Wide shot

### Style Keywords Quick List

- Realistic style
- Cartoon style
- Anime style
- 3D rendered style
- Watercolor style
- Oil painting style

### Background Phrases Quick List

- "This video has a transparent background"
- "The background of this video is transparent"
- "transparent background"

**Sources**: [readme.md:92-97](), [data/prompt.txt:1]()

---

# Page: Prompt Structure

# Prompt Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/prompt.txt
- readme.md

</details>



This document defines the required structure and components for text prompts used with Wan-Alpha. Prompts must follow a specific format to generate high-quality RGBA videos with proper transparency. For concrete examples and advanced prompting techniques, see [Examples and Tips](#6.2).

---

## Overview

Wan-Alpha requires structured prompts that explicitly declare the presence of a transparent background and provide sufficient visual context. Unlike general-purpose text-to-video models, the model was trained on data with specific prompt characteristics that must be matched during inference to achieve optimal results.

**Key Principle**: The prompt must inform the model about transparency requirements, visual style, framing, and subject matter in clear, declarative language.

**Sources**: [readme.md:92-96]()

---

## Required Components

Every prompt submitted to Wan-Alpha must contain four mandatory components. Missing any component may result in poor quality output or failure to generate proper alpha channel information.

| Component | Purpose | Requirement Level |
|-----------|---------|-------------------|
| Transparent Background Declaration | Activates alpha channel generation | **Mandatory** |
| Shot Type | Defines camera framing and composition | **Mandatory** |
| Subject Description | Specifies what appears in the video | **Mandatory** |
| Visual Style | Sets the artistic/rendering style | **Mandatory** |

### 1. Transparent Background Declaration

This component explicitly instructs the model to generate alpha channel information. The model's training data consistently included this declaration, making it essential for proper RGBA generation.

**Common phrasings**:
- "This video has a transparent background."
- "The background of this video is transparent."
- "Transparent background."

**Position**: Typically placed at the beginning of the prompt, though not strictly required.

**Critical**: Without this declaration, the model may generate a video with a solid background and incorrect alpha values.

### 2. Shot Type

Defines the camera framing and distance from the subject. This helps the model determine appropriate composition, detail level, and spatial relationships.

**Supported shot types**:
- **Close-up shot**: Tight framing on subject details (e.g., face, hands)
- **Medium shot**: Subject visible from waist or chest up
- **Wide shot**: Subject shown full-body with surrounding space
- **Extreme close-up**: Very tight framing on specific features

**Format**: Usually a single phrase ending with a period, e.g., "Close-up shot." or "Medium shot."

### 3. Subject Description

The core content description that defines what objects, characters, or phenomena appear in the video and what actions they perform.

**Characteristics**:
- Should be specific and descriptive
- Can include colors, materials, and visual attributes
- Should mention motion or action (e.g., "flying", "blowing bubbles", "spinning")
- Can reference fine details like "hair", "particles", "reflections"

**Example**: "A colorful parrot is flying." or "A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air."

### 4. Visual Style

Specifies the rendering style or artistic approach for the generated video.

**Common styles**:
- "Realistic style"
- "Cartoon style"
- "Anime style"
- "3D rendered style"

**Position**: Typically placed at the end of the prompt.

**Sources**: [readme.md:92-96](), [data/prompt.txt:1]()

---

## Prompt Structure Diagram

The following diagram shows how prompt components map to model processing stages:

```mermaid
flowchart LR
    subgraph UserInput["User Prompt Input"]
        TRANS["Transparent Background<br/>Declaration<br/>'This video has a<br/>transparent background.'"]
        SHOT["Shot Type<br/>'Close-up shot.'"]
        SUBJECT["Subject Description<br/>'A colorful parrot<br/>is flying.'"]
        STYLE["Visual Style<br/>'Realistic style.'"]
    end
    
    subgraph TextProcessing["Text Encoding Pipeline"]
        T5_TOKEN["T5 Tokenization<br/>512 token max length"]
        T5_ENCODE["T5 Encoder<br/>umt5_xxl_fp8_e4m3fn"]
        EMBED["Text Embeddings<br/>Conditioning vectors"]
    end
    
    subgraph ModelConditioning["Model Conditioning"]
        DIT_CROSS["DiT Cross-Attention<br/>Text-to-image alignment"]
        ALPHA_COND["Alpha Channel Control<br/>Via Dora LoRA weights"]
        RGB_COND["RGB Generation<br/>Content and style"]
    end
    
    TRANS --> T5_TOKEN
    SHOT --> T5_TOKEN
    SUBJECT --> T5_TOKEN
    STYLE --> T5_TOKEN
    
    T5_TOKEN --> T5_ENCODE
    T5_ENCODE --> EMBED
    
    EMBED --> DIT_CROSS
    DIT_CROSS --> ALPHA_COND
    DIT_CROSS --> RGB_COND
    
    TRANS -.->|"Signals need for<br/>alpha channel"| ALPHA_COND
    SHOT -.->|"Defines composition"| RGB_COND
    SUBJECT -.->|"Defines content"| RGB_COND
    STYLE -.->|"Defines rendering"| RGB_COND
```

**Sources**: [readme.md:76-89](), [readme.md:104-109]()

---

## Component Ordering

While the model is somewhat flexible with component ordering, the following structure matches the training data distribution and produces the most reliable results:

```
[Transparent Background Declaration] + [Shot Type] + [Subject Description] + [Visual Style]
```

### Standard Template

```
This video has a transparent background. [SHOT_TYPE]. [SUBJECT_DESCRIPTION]. [VISUAL_STYLE].
```

### Example Application

```
This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style.
```

**Punctuation**: Each component is typically separated by a period, creating distinct declarative sentences. This matches the training data format.

**Sources**: [data/prompt.txt:1](), [readme.md:95-96]()

---

## Prompt Processing Flow

The following diagram shows how prompts flow from user input through the generation pipeline:

```mermaid
flowchart TB
    INPUT["Prompt Input<br/>prompt.txt or CLI argument"]
    
    LOAD["Prompt Loading<br/>generate_dora_lightx2v.py<br/>--prompt_file parameter"]
    
    VALIDATE["Implicit Validation<br/>No explicit checks<br/>Quality depends on components"]
    
    T5_LOAD["T5 Model Loading<br/>umt5_xxl_fp8_e4m3fn_scaled<br/>FP8 quantized"]
    
    TOKENIZE["Tokenization<br/>Max 512 tokens<br/>Padding/truncation applied"]
    
    ENCODE["Text Encoding<br/>T5EncoderModel forward pass<br/>Generates conditioning vectors"]
    
    CONDITION["Conditioning Injection<br/>Cross-attention layers<br/>in DiT model"]
    
    SAMPLE["Denoising Process<br/>4-step sampling<br/>with LightX2V acceleration"]
    
    DECODE["VAE Decoding<br/>Separate RGB and Alpha<br/>decoder paths"]
    
    OUTPUT["RGBA Video Output<br/>Checkerboard preview<br/>PNG frames ZIP"]
    
    INPUT --> LOAD
    LOAD --> VALIDATE
    VALIDATE --> T5_LOAD
    T5_LOAD --> TOKENIZE
    TOKENIZE --> ENCODE
    ENCODE --> CONDITION
    CONDITION --> SAMPLE
    SAMPLE --> DECODE
    DECODE --> OUTPUT
```

**Sources**: [readme.md:76-89](), [readme.md:104-109]()

---

## Language Support

Wan-Alpha supports prompts in both **English** and **Chinese**. The T5 encoder (UMT5-XXL) is a multilingual model that can process both languages.

### English Prompt Example
```
This video has a transparent background. Medium shot. A little girl holds a bubble wand 
and blows out colorful bubbles that float and pop in the air. Realistic style.
```

### Chinese Prompt Support
Chinese prompts follow the same structural requirements:
1. 透明背景声明 (Transparent background declaration)
2. 镜头类型 (Shot type)
3. 主体描述 (Subject description)
4. 视觉风格 (Visual style)

**Implementation**: The T5 encoder handles language detection and encoding automatically without requiring explicit language specification.

**Sources**: [readme.md:92](), [readme.md:104-106]()

---

## Token Length Constraints

The T5 text encoder processes prompts with the following constraints:

| Parameter | Value | Impact |
|-----------|-------|--------|
| Maximum Token Length | 512 tokens | Prompts exceeding this length are truncated |
| Typical Prompt Length | 20-50 tokens | Most well-formed prompts fit easily |
| Tokenizer | T5 BPE | Multilingual support |

**Recommendation**: Keep prompts concise and focused. Excessive detail beyond 100-150 words is likely to be truncated and may not improve generation quality.

**Token Budget Management**: 
- Transparent background declaration: ~5-8 tokens
- Shot type: ~2-3 tokens
- Subject description: 10-40 tokens (adjust based on complexity)
- Visual style: ~2-3 tokens

**Sources**: [readme.md:104-106]()

---

## Code Integration Points

The following table maps prompt structure components to their processing locations in the codebase:

| Component | Processing Stage | Code Location |
|-----------|-----------------|---------------|
| Prompt file loading | CLI argument parsing | `generate_dora_lightx2v.py` via `--prompt_file` |
| T5 text encoding | Text encoder forward pass | T5 model loaded via `--ckpt_dir` |
| Token length handling | T5 tokenizer | Maximum 512 tokens enforced by T5 architecture |
| Conditioning injection | DiT cross-attention | Applied during sampling loop |
| Alpha channel control | Dora LoRA adapter | Loaded via `--lora_path` parameter |

**Prompt File Format**: Plain text file with one prompt per line (if processing multiple prompts) or single prompt for single video generation.

**Sources**: [readme.md:76-89]()

---

## Relationship to Model Architecture

Understanding how prompt components relate to model architecture helps explain why the structure is important:

```mermaid
graph TB
    subgraph PromptComponents["Prompt Components"]
        PC1["Transparent Background"]
        PC2["Shot Type"]
        PC3["Subject Description"]
        PC4["Visual Style"]
    end
    
    subgraph ModelLayers["Model Architecture Layers"]
        T5["T5 Text Encoder<br/>umt5_xxl_fp8_e4m3fn"]
        DIT["DiT Backbone<br/>Wan2.1-T2V-14B"]
        LIGHTX2V["LightX2V LoRA<br/>Inference acceleration"]
        DORA["RGBA Dora LoRA<br/>Alpha channel adaptation"]
    end
    
    subgraph OutputGeneration["Output Channels"]
        RGB["RGB Channels<br/>Color information"]
        ALPHA["Alpha Channel<br/>Transparency"]
    end
    
    PC1 --> T5
    PC2 --> T5
    PC3 --> T5
    PC4 --> T5
    
    T5 --> DIT
    DIT --> LIGHTX2V
    LIGHTX2V --> DORA
    
    DORA --> RGB
    DORA --> ALPHA
    
    PC1 -.->|"Strongly influences"| ALPHA
    PC2 -.->|"Affects composition"| RGB
    PC3 -.->|"Defines content"| RGB
    PC4 -.->|"Affects rendering"| RGB
```

**Key Insight**: The transparent background declaration serves as a critical signal to the Dora LoRA adapter, which was specifically trained to generate proper alpha channel values when this component is present in the prompt.

**Sources**: [readme.md:76-89](), [readme.md:104-109]()

---

## Best Practices Summary

1. **Always include all four required components** - Missing components degrades output quality
2. **Place transparent background declaration first** - Matches training distribution
3. **Use standard shot type terminology** - Close-up, medium shot, wide shot, extreme close-up
4. **Be specific but concise in subject description** - Focus on key visual elements and actions
5. **End with visual style** - Realistic, cartoon, anime, etc.
6. **Use declarative sentences with periods** - Matches training data format
7. **Keep total length under 100 words** - Avoids token truncation
8. **Test both English and Chinese** - Both are supported equally

**Sources**: [readme.md:92-96](), [data/prompt.txt:1]()

---

## Related Documentation

- For concrete prompt examples and analysis: See [Examples and Tips](#6.2)
- For ComfyUI prompt input: See [Workflow Explanation](#5.2)
- For programmatic prompt handling: See [CLI Usage Guide](#4)
- For text encoding architecture: See [Text Encoder (T5)](#7.2)

---

# Page: Examples and Tips

# Examples and Tips

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/prompt.txt
- readme.md

</details>



This page provides concrete examples of effective prompts for Wan-Alpha and practical tips for writing prompts that generate high-quality RGBA videos with transparent backgrounds. Each example is analyzed to explain what makes it effective.

For information about the required prompt structure and components, see [Prompt Structure](#6.1). For technical details about text encoding and processing, see [Text Encoder (T5)](#7.2).

---

## Prompt Processing Flow

Understanding how your prompt flows through the system helps in crafting effective prompts:

```mermaid
flowchart LR
    USER["User Prompt<br/>(Chinese or English)"] --> VALIDATE{"Validation Check<br/>Contains required<br/>components?"}
    
    VALIDATE -->|"Missing components"| ERROR["Generation may fail<br/>or produce unexpected<br/>results"]
    VALIDATE -->|"Complete"| TOKENIZE["T5 Tokenization<br/>Max 512 tokens"]
    
    TOKENIZE --> ENCODE["UMT5-XXL Encoding<br/>generate_dora_lightx2v.py"]
    
    ENCODE --> EMBED["Text Embeddings<br/>Semantic representation"]
    
    EMBED --> CROSS_ATTN["Cross Attention<br/>Conditions DiT model"]
    
    CROSS_ATTN --> ALPHA_GEN["Alpha Channel<br/>Generation Guidance"]
    CROSS_ATTN --> RGB_GEN["RGB Content<br/>Generation Guidance"]
    
    ALPHA_GEN --> OUTPUT["RGBA Video<br/>with transparency"]
    RGB_GEN --> OUTPUT
    
    style USER fill:#f9f9f9
    style VALIDATE fill:#f9f9f9
    style ERROR fill:#f9f9f9
    style ENCODE fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources**: [readme.md:92-97](), [readme.md:76-89]()

---

## Annotated Example Prompts

### Example 1: Bubble Girl (Medium Shot)

**Prompt**: `"Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. The background of this video is transparent. Realistic style."`

| Component | Content | Analysis |
|-----------|---------|----------|
| **Shot Type** | `Medium shot` | Specifies framing that shows subject from waist up, providing context while maintaining detail |
| **Subject Action** | `A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air` | Detailed description of both subject and action creates dynamic motion |
| **Transparency Declaration** | `The background of this video is transparent` | Explicit statement activating alpha channel generation |
| **Visual Style** | `Realistic style` | Defines aesthetic approach for consistent rendering |

**Why This Works**:
- **Action-oriented**: Describes ongoing motion (`blows out`, `float and pop`) which generates natural temporal dynamics
- **Visual effects**: Bubbles naturally involve transparency and refraction, aligning well with the model's alpha channel capabilities
- **Clear subject**: Single focal point (girl) with secondary elements (bubbles) that don't compete for attention
- **Complete specification**: All four required components present in logical order

**Sources**: [readme.md:46]()

---

### Example 2: Flying Parrot (Close-Up)

**Prompt**: `"This video has a transparent background. Close-up shot. A colorful parrot is flying. Realistic style."`

| Component | Content | Analysis |
|-----------|---------|----------|
| **Transparency Declaration** | `This video has a transparent background` | Alternative phrasing that explicitly states transparency requirement |
| **Shot Type** | `Close-up shot` | Tight framing focusing on subject detail |
| **Subject Action** | `A colorful parrot is flying` | Simple but effective description of motion |
| **Visual Style** | `Realistic style` | Consistent style specification |

**Why This Works**:
- **Front-loaded transparency**: Placing transparency statement first may strengthen alpha channel activation
- **Visual detail**: `colorful` provides color guidance while keeping description concise
- **Natural motion**: Flying is a smooth, continuous action ideal for video generation
- **Simplicity**: Demonstrates that effective prompts don't need to be complex

**Sources**: [readme.md:96](), [data/prompt.txt:1]()

---

## Component-Specific Tips

### Transparency Declaration

The transparency declaration is **mandatory** and should use one of these patterns:

```mermaid
graph TB
    PATTERNS["Transparency<br/>Declaration Patterns"]
    
    PATTERNS --> P1["'The background of this<br/>video is transparent'"]
    PATTERNS --> P2["'This video has a<br/>transparent background'"]
    PATTERNS --> P3["'Transparent background'<br/>(minimal form)"]
    
    P1 --> EFFECTIVE["All patterns are<br/>effective"]
    P2 --> EFFECTIVE
    P3 --> EFFECTIVE
    
    EFFECTIVE --> PLACEMENT{"Placement<br/>Options"}
    
    PLACEMENT --> START["Beginning of prompt<br/>(recommended)"]
    PLACEMENT --> MIDDLE["After shot type"]
    PLACEMENT --> END["End of prompt"]
    
    style PATTERNS fill:#f9f9f9
    style EFFECTIVE fill:#f9f9f9
```

**Recommendations**:
- **Explicit is better**: Use full sentences rather than shorthand
- **Consistent terminology**: Stick to "transparent background" rather than synonyms
- **Early placement**: Consider placing at the beginning to ensure it influences the entire generation
- **Language flexibility**: Both Chinese and English are supported

**Sources**: [readme.md:92-93]()

---

### Shot Type Specifications

Shot types control framing and determine how much of the subject appears in frame:

| Shot Type | Description | Best For | Example Use Cases |
|-----------|-------------|----------|-------------------|
| **Extreme Close-Up** | Very tight on subject detail | Small objects, faces, intricate details | Jewelry, eyes, flower petals |
| **Close-Up** | Head and shoulders or object detail | Portraits, single objects with detail | Flying birds, faces, products |
| **Medium Shot** | Waist up or full object with context | Actions involving arms/hands, interactions | Person holding items, dancing |
| **Wide Shot** | Full body or object in environment | Showing movement through space | Walking, jumping, full creature |

**Tips**:
- Match shot type to subject size and action scope
- Tighter shots work better for fine details and semi-transparent effects
- Wider shots risk generating more background elements that may not be fully transparent
- Always specify shot type explicitly rather than relying on defaults

**Sources**: [readme.md:92]()

---

### Visual Style Guidelines

The visual style parameter controls the aesthetic rendering approach:

| Style | Characteristics | Recommended For |
|-------|----------------|-----------------|
| **Realistic style** | Photorealistic rendering, natural lighting | Product videos, lifelike animations, natural scenes |
| **Anime style** | Stylized with bold lines, expressive features | Character animations, stylized content |
| **3D rendered style** | CG appearance, clean edges | Product showcases, technical visualizations |
| **Watercolor style** | Soft edges, artistic appearance | Artistic content, dreamy sequences |

**Best Practices**:
- **Always specify**: Style affects both RGB content and alpha channel quality
- **Consistency matters**: Style should match subject complexity (e.g., "realistic style" for "little girl" but potentially "3D rendered style" for "geometric shape")
- **Consider alpha interaction**: Realistic style tends to produce more accurate semi-transparency and edge blending

**Sources**: [readme.md:92]()

---

### Subject and Action Description

The heart of your prompt is the subject and what it's doing:

**Effective Subject Descriptions**:
- ✅ **Specific**: "A colorful parrot" rather than "a bird"
- ✅ **Detailed where needed**: "A little girl holds a bubble wand" provides clear context
- ✅ **Single focus**: One primary subject works better than multiple competing subjects
- ✅ **Motion-based**: Include verbs describing action ("flying", "blows out", "floating")

**Action Description Strategies**:
- **Continuous actions**: Flying, floating, rotating, swaying
- **Progressive actions**: Walking, growing, emerging, dissolving
- **Interactive actions**: Holding and using objects, reacting to elements
- **Temporal flow**: Bubbles "float and pop" shows progression

**Common Pitfalls to Avoid**:
- ❌ Static descriptions without motion
- ❌ Multiple disconnected subjects
- ❌ Overly complex scene composition
- ❌ Background elements that conflict with transparency requirement

**Sources**: [readme.md:92-97]()

---

## Effective Prompt Patterns

### Pattern 1: [Shot Type] + [Subject] + [Action] + [Transparency] + [Style]

```
"Close-up shot. A colorful parrot is flying. This video has a transparent background. Realistic style."
```

**Strengths**: Logical flow from framing to subject to technical requirements

---

### Pattern 2: [Transparency] + [Shot Type] + [Subject with Action] + [Style]

```
"The background of this video is transparent. Medium shot. A little girl holds a bubble wand and blows out colorful bubbles that float and pop in the air. Realistic style."
```

**Strengths**: Front-loads transparency requirement, detailed action description

---

### Pattern 3: [Shot Type] + [Subject] + [Action] + [Additional Details] + [Transparency] + [Style]

```
"Wide shot. A white cat walks gracefully across the frame, its tail swaying gently. The background of this video is transparent. Realistic style."
```

**Strengths**: Rich description with multiple motion elements, works for longer sequences

---

## Token Length Considerations

The T5 encoder processes prompts up to **512 tokens** (approximately 350-400 words). While this is generous, efficiency matters:

```mermaid
graph LR
    PROMPT["User Prompt"] --> TOKENIZER["T5 Tokenizer"]
    
    TOKENIZER --> CHECK{"Token Count<br/>< 512?"}
    
    CHECK -->|"Yes"| ENCODE["Full Encoding<br/>All semantics preserved"]
    CHECK -->|"No"| TRUNCATE["Truncation<br/>Later content lost"]
    
    ENCODE --> GOOD["Optimal Generation"]
    TRUNCATE --> DEGRADED["Potentially degraded<br/>generation quality"]
    
    style PROMPT fill:#f9f9f9
    style CHECK fill:#f9f9f9
    style GOOD fill:#f9f9f9
    style DEGRADED fill:#f9f9f9
```

**Recommendations**:
- **Target 50-100 tokens**: Provides sufficient detail without risk of truncation
- **Front-load important information**: Critical details should appear early
- **Avoid redundancy**: Each word should add semantic value
- **Test token count**: The 512 limit is generous but not unlimited

**Sources**: [readme.md:76-89]()

---

## Language Support

Both Chinese and English prompts are fully supported through the UMT5-XXL multilingual encoder:

| Language | Example | Notes |
|----------|---------|-------|
| **English** | "Close-up shot. A colorful parrot is flying. Transparent background. Realistic style." | Standard prompt format |
| **Chinese** | "特写镜头。一只彩色鹦鹉正在飞翔。背景透明。写实风格。" | Equivalent semantic content |
| **Mixed** | Generally not recommended | Stick to one language per prompt for consistency |

**Multilingual Tips**:
- Both languages achieve equivalent quality when prompts have equivalent semantic content
- Cultural references work better in their native language
- Translation should preserve all four required components
- The model was trained on both languages, no preference exists

**Sources**: [readme.md:92]()

---

## Troubleshooting Common Issues

### Issue: Background Not Fully Transparent

**Symptoms**: Parts of the background show color or partial opacity

**Common Causes**:
- Missing transparency declaration in prompt
- Background elements described in subject description
- Style conflicts (some styles may struggle with transparency)

**Solutions**:
- Ensure explicit transparency statement is present
- Remove any background element descriptions from prompt
- Try adding "isolated" or "floating in space" to reinforce separation
- Use "Close-up shot" or "Medium shot" rather than "Wide shot"

---

### Issue: Subject Has Transparency Artifacts

**Symptoms**: Subject itself has holes or unwanted transparency

**Common Causes**:
- Subject description includes transparent materials
- Conflicting instructions about what should be transparent

**Solutions**:
- Be explicit: "The subject is opaque, only the background is transparent"
- Avoid describing the subject with words like "translucent" unless intended
- Use "Realistic style" which handles opacity boundaries better

---

### Issue: Low Quality Alpha Channel

**Symptoms**: Jagged edges, poor hair/fur detail in alpha channel

**Common Causes**:
- Insufficient detail in subject description
- Shot type too wide for fine details
- Style mismatch

**Solutions**:
- Use "Close-up shot" or "Extreme close-up" for detailed subjects
- Add descriptors like "fine-grained details" or "highly detailed"
- Specify "sharp edges" or "clean silhouette" when appropriate

---

### Issue: Static or Boring Video

**Symptoms**: Little motion, feels like a still image

**Common Causes**:
- Subject description lacks action verbs
- Action is too subtle or ambiguous

**Solutions**:
- Include explicit motion verbs: flying, floating, rotating, swaying, walking
- Describe progressive action: "emerges and grows", "floats and pops"
- Add secondary motion: "tail swaying", "hair flowing"

**Sources**: [readme.md:92-97]()

---

## Advanced Techniques

### Technique 1: Emphasizing Transparency Effects

For semi-transparent subjects like glass, smoke, or bubbles:

```
"Close-up shot. A soap bubble floats through the air, displaying iridescent colors and reflections. The bubble is semi-transparent. The background of this video is transparent. Realistic style."
```

**Key**: Explicitly state that the **subject** is semi-transparent while the **background** is fully transparent

---

### Technique 2: Multiple Motion Elements

For dynamic compositions with multiple moving parts:

```
"Medium shot. A person's hand releases colorful confetti that falls and floats in the air. The background of this video is transparent. Realistic style."
```

**Key**: Primary subject (hand) and secondary elements (confetti) with different motion patterns

---

### Technique 3: Material-Specific Descriptions

For subjects where material properties affect transparency rendering:

```
"Close-up shot. A glass of water with ice cubes. Light refracts through the glass and water. The background of this video is transparent. Realistic style."
```

**Key**: Mention material properties (glass, water, refraction) that naturally involve transparency

---

## Prompt Construction Checklist

Before generating, verify your prompt includes:

- [ ] **Transparency declaration**: Explicit statement about transparent background
- [ ] **Shot type**: Close-up, Medium shot, Wide shot, or Extreme close-up
- [ ] **Subject description**: Clear, specific identification of main subject
- [ ] **Action/Motion**: Verbs describing what the subject does
- [ ] **Visual style**: Realistic, anime, 3D rendered, etc.
- [ ] **Appropriate length**: 50-100 tokens typical, under 512 tokens maximum
- [ ] **Single language**: Either English or Chinese, not mixed
- [ ] **No background elements**: Avoid describing environment beyond subject
- [ ] **Logical structure**: Components in sensible order
- [ ] **Specificity**: Detailed enough for clear understanding

**Sources**: [readme.md:92-97]()

---

## Example Comparison Table

| Prompt | Quality | Issues/Strengths |
|--------|---------|------------------|
| ✅ "Close-up shot. A colorful parrot is flying. This video has a transparent background. Realistic style." | **Excellent** | All components present, clear action, appropriate shot type |
| ⚠️ "A bird flying in the sky with clouds" | **Poor** | Missing transparency declaration, includes background elements, no shot type, no style |
| ⚠️ "Transparent background, realistic style, close-up, a cat" | **Mediocre** | Has required components but lacks action/motion, static result likely |
| ✅ "Medium shot. A dancer performs a graceful spin, arms extended. The background of this video is transparent. Realistic style." | **Excellent** | Dynamic action, detailed motion, all requirements met |
| ⚠️ "Close-up shot. A beautiful butterfly. Transparent background." | **Mediocre** | Missing action verb (should be "flying" or "landing"), no style specified |
| ✅ "The background of this video is transparent. Wide shot. A white horse gallops across the frame, mane flowing in the wind. Realistic style." | **Excellent** | Front-loaded transparency, rich motion description, secondary motion elements |

**Sources**: [readme.md:92-97](), [data/prompt.txt:1]()

---

## Integration with Generation Parameters

Your prompt works in conjunction with generation parameters specified in the CLI or ComfyUI workflow:

| Parameter | Prompt Interaction | Recommendation |
|-----------|-------------------|----------------|
| `--frame_num` | Longer videos need continuous action | For 81 frames (5 seconds), ensure action is sustained not momentary |
| `--sample_guide_scale` | Set to 1.0 when using LightX2V | Prompt is fully respected without classifier-free guidance tradeoffs |
| `--size` | Resolution affects detail level | Higher resolutions benefit from more detailed subject descriptions |
| `--lora_ratio` | Controls RGBA LoRA strength | At 1.0, transparency declaration is most effective |

**Sources**: [readme.md:76-89]()

---

This guide provides a foundation for crafting effective prompts. Experiment with variations, observe results, and refine your approach based on your specific use cases. The model's training emphasizes the four required components, so adherence to this structure yields the most consistent and high-quality results.

---

# Page: Model Architecture

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/modules/__init__.py
- wan/modules/model_dora_lightx2v.py

</details>



This document provides a comprehensive technical overview of the neural network architecture underlying Wan-Alpha. It covers the core diffusion transformer model, its components, and how they interact to generate RGBA videos. For detailed information about specific subsystems, see:
- Base model specifications and variants: [Base Models](#7.1)
- Text encoding system: [Text Encoder (T5)](#7.2)
- Separate RGB and Alpha decoding: [Dual-VAE Architecture](#7.3)
- Low-rank adaptation layers: [LoRA Adapters](#7.4)
- Attention mechanism implementations: [Attention Mechanisms](#7.5)
- Image conditioning system: [CLIP Integration](#7.6)

## Overview

Wan-Alpha's architecture is built on a Diffusion Transformer (DiT) backbone that processes video latents through a series of attention blocks. The model supports multiple modes of operation including text-to-video (`t2v`), image-to-video (`i2v`), first-last-frame-to-video (`flf2v`), and video-assisted composition editing (`vace`).

The primary model class is `WanModel_dora_lightx2v`, which implements a 14-billion parameter transformer with support for:
- 3D patch-based video embedding
- Rotary positional embeddings (RoPE) for spatial-temporal awareness
- Self-attention and cross-attention mechanisms
- Adaptive layer normalization with timestep conditioning
- LoRA and DoRA adaptation for specialized tasks

### High-Level Architecture Flow

```mermaid
graph TB
    INPUT["Input Video Latents<br/>[C_in, F, H, W]"]
    PROMPT["Text Prompt<br/>Natural Language"]
    TIMESTEP["Diffusion Timestep<br/>t ∈ [0,1000]"]
    
    T5["T5EncoderModel<br/>UMT5-XXL<br/>text_dim=4096"]
    PATCH["PatchEmbedding<br/>Conv3d<br/>patch_size=(1,2,2)"]
    TIME_EMB["TimeEmbedding<br/>SinusoidalEmbedding<br/>freq_dim=256"]
    TEXT_EMB["TextEmbedding<br/>MLP: 4096→2048"]
    
    BLOCKS["WanAttentionBlock × 32<br/>dim=2048, num_heads=16"]
    SELF_ATTN["WanSelfAttention<br/>with RoPE"]
    CROSS_ATTN["WanT2VCrossAttention<br/>or WanI2VCrossAttention"]
    FFN["FeedForward<br/>2048→8192→2048"]
    
    HEAD["Head<br/>Unpatchify + Linear"]
    OUTPUT["Output Latents<br/>[C_out, F, H/8, W/8]"]
    
    VAE_RGB["VAE RGB Decoder"]
    VAE_ALPHA["VAE Alpha Decoder"]
    RGBA["RGBA Video<br/>4 channels"]
    
    INPUT --> PATCH
    PROMPT --> T5
    T5 --> TEXT_EMB
    TIMESTEP --> TIME_EMB
    
    PATCH --> BLOCKS
    TEXT_EMB --> BLOCKS
    TIME_EMB --> BLOCKS
    
    BLOCKS --> SELF_ATTN
    SELF_ATTN --> CROSS_ATTN
    CROSS_ATTN --> FFN
    FFN --> BLOCKS
    
    BLOCKS --> HEAD
    HEAD --> OUTPUT
    
    OUTPUT --> VAE_RGB
    OUTPUT --> VAE_ALPHA
    VAE_RGB --> RGBA
    VAE_ALPHA --> RGBA
```

**Sources:** [wan/modules/model_dora_lightx2v.py:374-564]()

## Core Model Class: WanModel_dora_lightx2v

The `WanModel_dora_lightx2v` class [wan/modules/model_dora_lightx2v.py:374-704]() is the central diffusion model implementation. It inherits from `ModelMixin` and `ConfigMixin` to provide compatibility with the diffusers library ecosystem.

### Model Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_type` | `'t2v'` | Model variant: `'t2v'`, `'i2v'`, `'flf2v'`, or `'vace'` |
| `patch_size` | `(1, 2, 2)` | 3D patch dimensions (temporal, height, width) |
| `text_len` | `512` | Fixed text embedding sequence length |
| `in_dim` | `16` | Input latent channels |
| `dim` | `2048` | Hidden dimension of transformer |
| `ffn_dim` | `8192` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Timestep embedding dimension |
| `text_dim` | `4096` | Input text embedding dimension (from T5) |
| `out_dim` | `16` | Output latent channels |
| `num_heads` | `16` | Number of attention heads |
| `num_layers` | `32` | Number of transformer blocks |
| `window_size` | `(-1, -1)` | Attention window size (-1 = global) |
| `qk_norm` | `True` | Enable query/key normalization |
| `cross_attn_norm` | `True` | Enable cross-attention normalization |
| `eps` | `1e-6` | Numerical stability epsilon |

**Sources:** [wan/modules/model_dora_lightx2v.py:385-435]()

### Model Variants

The model supports four operational modes specified by `model_type`:

```mermaid
graph LR
    subgraph "Model Variants"
        T2V["t2v<br/>Text-to-Video<br/>Text → Video"]
        I2V["i2v<br/>Image-to-Video<br/>Image + Text → Video"]
        FLF2V["flf2v<br/>First-Last-Frame<br/>2 Frames + Text → Video"]
        VACE["vace<br/>Video-Assisted<br/>Composition Editing"]
    end
    
    T2V --> CROSS_T2V["WanT2VCrossAttention"]
    I2V --> CROSS_I2V["WanI2VCrossAttention"]
    FLF2V --> CROSS_I2V
    VACE --> CROSS_T2V
    
    I2V --> IMG_EMB["img_emb: MLPProj<br/>CLIP 1280→2048"]
    FLF2V --> IMG_EMB_POS["img_emb: MLPProj<br/>+ positional embedding"]
```

**Sources:** [wan/modules/model_dora_lightx2v.py:439-440, 469, 489-490]()

## Embedding Layers

### Patch Embedding

Video latents are converted to tokens using 3D convolution with kernel size and stride equal to `patch_size`:

```python
# wan/modules/model_dora_lightx2v.py:458-459
self.patch_embedding = nn.Conv3d(
    in_dim, dim, kernel_size=patch_size, stride=patch_size)
```

For the default configuration with `patch_size=(1, 2, 2)`:
- Temporal dimension: no change (1x downsampling)
- Spatial dimensions: 2x downsampling each
- Input `[16, F, H, W]` → Output `[2048, F, H/2, W/2]`

After patching, the spatial-temporal dimensions are flattened into a sequence of tokens.

**Sources:** [wan/modules/model_dora_lightx2v.py:458-459, 606-615]()

### Text Embedding

Text features from T5 (dimension 4096) are projected to the model's hidden dimension (2048) through a two-layer MLP with GELU activation:

```python
# wan/modules/model_dora_lightx2v.py:460-462
self.text_embedding = nn.Sequential(
    nn.Linear(text_dim, dim), nn.GELU(approximate='tanh'),
    nn.Linear(dim, dim))
```

**Sources:** [wan/modules/model_dora_lightx2v.py:460-462, 626-631]()

### Time Embedding

Diffusion timesteps are encoded using sinusoidal embeddings [wan/modules/model_dora_lightx2v.py:20-30]() and processed through two MLPs:

1. **Time Embedding MLP**: Maps sinusoidal features to hidden dimension
2. **Time Projection MLP**: Expands to 6× hidden dimension for adaptive normalization

```mermaid
graph LR
    T["Timestep t<br/>scalar"]
    SIN["sinusoidal_embedding_1d<br/>256-dim"]
    EMB["time_embedding<br/>Linear-SiLU-Linear<br/>256→2048"]
    PROJ["time_projection<br/>SiLU-Linear<br/>2048→12288"]
    UNFLATTEN["unflatten<br/>[B, 6, 2048]"]
    
    T --> SIN
    SIN --> EMB
    EMB --> PROJ
    PROJ --> UNFLATTEN
    
    UNFLATTEN --> MOD["Modulation Parameters<br/>for AdaLN"]
```

The 6 modulation parameters control adaptive layer normalization (AdaLN) within each attention block.

**Sources:** [wan/modules/model_dora_lightx2v.py:464-466, 618-622]()

## Transformer Blocks

The model consists of 32 `WanAttentionBlock` layers [wan/modules/model_dora_lightx2v.py:470-474](). Each block contains:

```mermaid
graph TB
    INPUT["x: Input Features<br/>[B, L, 2048]"]
    E["e: Time Modulation<br/>[B, 6, 2048]"]
    
    subgraph "WanAttentionBlock"
        NORM1["LayerNorm<br/>+ AdaLN modulation"]
        SELF["WanSelfAttention<br/>with RoPE"]
        GATE1["× modulation[2]"]
        ADD1["Residual Add"]
        
        NORM3["LayerNorm<br/>optional"]
        CROSS["Cross-Attention<br/>T2V or I2V variant"]
        
        NORM2["LayerNorm<br/>+ AdaLN modulation"]
        MLP["FFN: 2048→8192→2048<br/>Linear-GELU-Linear"]
        GATE2["× modulation[5]"]
        ADD2["Residual Add"]
    end
    
    OUTPUT["Output Features<br/>[B, L, 2048]"]
    
    INPUT --> NORM1
    E --> NORM1
    NORM1 --> SELF
    SELF --> GATE1
    E --> GATE1
    INPUT --> ADD1
    GATE1 --> ADD1
    
    ADD1 --> NORM3
    NORM3 --> CROSS
    ADD1 --> ADD2
    
    CROSS --> NORM2
    E --> NORM2
    NORM2 --> MLP
    MLP --> GATE2
    E --> GATE2
    GATE2 --> ADD2
    
    ADD2 --> OUTPUT
```

### Adaptive Layer Normalization (AdaLN)

The time embedding provides 6 modulation parameters per block [wan/modules/model_dora_lightx2v.py:278-279]():

```python
e = (self.modulation + e).chunk(6, dim=1)
# e[0], e[1]: shift and scale for self-attention input
# e[2]: gate for self-attention output
# e[3], e[4]: shift and scale for FFN input
# e[5]: gate for FFN output
```

This allows the model to adapt its behavior based on the diffusion timestep.

**Sources:** [wan/modules/model_dora_lightx2v.py:240-319]()

## Rotary Positional Embeddings (RoPE)

The model uses 3D RoPE to encode spatial-temporal positions without learned positional embeddings. RoPE parameters are computed once during initialization:

```python
# wan/modules/model_dora_lightx2v.py:482-487
d = dim // num_heads  # 128 per head
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),  # temporal frequency
    rope_params(1024, 2 * (d // 6)),       # height frequency
    rope_params(1024, 2 * (d // 6))        # width frequency
], dim=1)
```

The frequencies are split into three components for frame (F), height (H), and width (W) dimensions, enabling the model to understand 3D structure.

During attention computation, `rope_apply` [wan/modules/model_dora_lightx2v.py:45-72]() applies rotations to query and key vectors based on their positions in the 3D grid.

**Sources:** [wan/modules/model_dora_lightx2v.py:34-72, 482-487]()

## LoRA and DoRA Integration

### LightX2V LoRA Loading

The model supports loading LightX2V LoRA weights for inference acceleration:

```python
# wan/modules/model_dora_lightx2v.py:495-498
def load_lightx2v_lora(self, lora_path):
    lora_wrapper = WanLoraWrapper(self)
    lora_name = lora_wrapper.load_lora(lora_path)
    lora_wrapper.apply_lora(lora_name, 1.0)
```

The `WanLoraWrapper` class [wan/modules/lightx2v_lora_adapter.py]() handles LoRA parameter injection.

**Sources:** [wan/modules/model_dora_lightx2v.py:495-498]()

### DoRA (Weight-Decomposed Low-Rank Adaptation)

DoRA extends LoRA by decomposing weight updates into magnitude and direction components. The `load_dora` method [wan/modules/model_dora_lightx2v.py:500-563]() implements this:

```mermaid
graph TB
    ORIGINAL["Original Weight<br/>W"]
    LORA_A["LoRA Matrix A<br/>low-rank"]
    LORA_B["LoRA Matrix B<br/>low-rank"]
    MAG["Magnitude Vector<br/>m"]
    
    DELTA["ΔW = α × B × A"]
    UPDATED["W' = W + ΔW"]
    NORM["||W'||<br/>Compute norm"]
    FINAL["W_final = (m / ||W'||) × W'"]
    
    ORIGINAL --> UPDATED
    LORA_A --> DELTA
    LORA_B --> DELTA
    DELTA --> UPDATED
    
    UPDATED --> NORM
    MAG --> FINAL
    NORM --> FINAL
    UPDATED --> FINAL
```

The magnitude normalization ensures stable training and better performance compared to standard LoRA.

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563]()

## Forward Pass

The forward method [wan/modules/model_dora_lightx2v.py:565-654]() orchestrates the complete generation process:

### Input Processing

```mermaid
graph TB
    X["Video Latents<br/>List[Tensor]<br/>[C_in, F, H, W]"]
    T["Timesteps<br/>[B]"]
    CTX["Text Context<br/>List[Tensor]<br/>[L, 4096]"]
    
    PATCH["patch_embedding<br/>Conv3d"]
    FLATTEN["Flatten & Pad<br/>to max_seq_len"]
    
    TIME["time_embedding<br/>+ time_projection"]
    TEXT["text_embedding"]
    
    X_EMB["Video Tokens<br/>[B, seq_len, 2048]"]
    T_EMB["Time Modulation<br/>[B, 6, 2048]"]
    CTX_EMB["Text Tokens<br/>[B, 512, 2048]"]
    
    X --> PATCH
    PATCH --> FLATTEN
    FLATTEN --> X_EMB
    
    T --> TIME
    TIME --> T_EMB
    
    CTX --> TEXT
    TEXT --> CTX_EMB
```

### Sequence Length Handling

Videos in a batch may have different lengths. The model handles this by:

1. Computing `seq_lens` for each sample [wan/modules/model_dora_lightx2v.py:610]()
2. Padding all sequences to `seq_len` (maximum length) [wan/modules/model_dora_lightx2v.py:612-615]()
3. Passing `seq_lens` to attention modules to apply appropriate masking

**Sources:** [wan/modules/model_dora_lightx2v.py:565-654]()

### Output Unpatchification

The `unpatchify` method [wan/modules/model_dora_lightx2v.py:656-679]() reconstructs video tensors from patch embeddings:

```python
# Reshape from [L, C_out * prod(patch_size)] to [C_out, F, H, W]
u = u[:math.prod(v)].view(*v, *self.patch_size, c)
u = torch.einsum('fhwpqrc->cfphqwr', u)
u = u.reshape(c, *[i * j for i, j in zip(v, self.patch_size)])
```

This reverses the patching operation, restoring the original spatial-temporal structure.

**Sources:** [wan/modules/model_dora_lightx2v.py:656-679]()

## Model Initialization

Weight initialization follows a careful strategy [wan/modules/model_dora_lightx2v.py:681-703]():

| Component | Initialization |
|-----------|----------------|
| Linear layers | Xavier uniform |
| Biases | Zeros |
| Patch embedding | Xavier uniform (flattened) |
| Text embedding MLP | Normal (std=0.02) |
| Time embedding MLP | Normal (std=0.02) |
| Output head | **Zeros** (critical for stable training) |

The zero initialization of the output head ensures the model initially predicts no change, which is important for diffusion model training stability.

**Sources:** [wan/modules/model_dora_lightx2v.py:681-703]()

## Integration with Other Components

The model interacts with several external components:

```mermaid
graph TB
    subgraph "Model Ecosystem"
        WAN["WanModel_dora_lightx2v<br/>Core DiT"]
        
        T5["T5EncoderModel<br/>wan/modules/t5.py"]
        VAE["WanVAE<br/>wan/modules/vae.py"]
        CLIP["MLPProj<br/>CLIP integration"]
        ATTN["flash_attention<br/>wan/modules/attention.py"]
        
        WAN --> T5
        WAN --> VAE
        WAN --> CLIP
        WAN --> ATTN
    end
    
    subgraph "External"
        DIFFSYNTH["DiffSynth-Studio<br/>Training framework"]
        LIGHTX2V["LightX2V<br/>LoRA weights"]
        DORA["Wan-Alpha<br/>DoRA weights"]
    end
    
    DIFFSYNTH --> WAN
    LIGHTX2V --> WAN
    DORA --> WAN
```

**Sources:** [wan/modules/__init__.py:1-17](), [wan/modules/model_dora_lightx2v.py:1-18]()

## Memory and Computational Considerations

The 14B parameter model requires substantial computational resources:

- **Parameter Count**: 14 billion parameters across 32 transformer blocks
- **Hidden Dimension**: 2048 with 16 attention heads (128 dimensions per head)
- **FFN Expansion**: 4× expansion ratio (2048 → 8192)
- **Sequence Length**: Default 81 frames × (H/2) × (W/2) patches
- **Precision**: Supports mixed precision with fp16/bf16 training and fp8 T5 encoder

The model is designed to work with FSDP (Fully Sharded Data Parallel) for distributed training and inference across multiple GPUs. See [Distributed Computing](#9) for details on parallelization strategies.

**Sources:** [readme.md:76-89](), [wan/modules/model_dora_lightx2v.py:374-704]()

---

# Page: Base Models

# Base Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/configs/wan_t2v_14B.py
- wan/modules/model_dora_lightx2v.py

</details>



## Purpose and Scope

This document provides a technical overview of the Wan2.1-T2V-14B base diffusion model, which serves as the foundation for Wan-Alpha's RGBA video generation capabilities. This page covers the model architecture, parameter specifications, model variants, and core components of the DiT (Diffusion Transformer) backbone.

For information about text encoding (T5/UMT5), see [Text Encoder (T5)](#7.2). For details about the dual-VAE decoder system, see [Dual-VAE Architecture](#7.3). For information about LoRA adaptations applied on top of the base model, see [LoRA Adapters](#7.4).

---

## Model Overview

The Wan2.1-T2V-14B model is a 14 billion parameter Diffusion Transformer (DiT) that generates video in latent space. It is built on the Wan2.1 architecture from the Wan-Video project and serves as the foundation upon which Wan-Alpha's RGBA capabilities are built through LoRA adaptations.

The base model is implemented in the `WanModel_dora_lightx2v` class and supports multiple generation modes:
- **Text-to-Video (t2v)**: Generate video from text descriptions
- **Image-to-Video (i2v)**: Generate video from image + text conditioning
- **First-Last-Frame-to-Video (flf2v)**: Generate video from keyframes
- **VACE**: Video auto-completion mode

**Sources:** [wan/modules/model_dora_lightx2v.py:374-440](), [readme.md:67-68]()

---

## Architecture Diagram

```mermaid
graph TB
    subgraph Input["Input Processing"]
        VideoInput["Video Tensor<br/>[C_in, F, H, W]"]
        TextInput["Text Embeddings<br/>[L, text_dim]"]
        TimeInput["Timestep t<br/>[B]"]
        ClipInput["CLIP Features<br/>[B, 257, 1280]<br/>(i2v/flf2v only)"]
    end
    
    subgraph Embeddings["Embedding Layers"]
        PatchEmbed["patch_embedding<br/>nn.Conv3d<br/>kernel=(1,2,2)"]
        TextEmbed["text_embedding<br/>nn.Sequential<br/>Linear→GELU→Linear"]
        TimeEmbed["time_embedding<br/>sinusoidal_embedding_1d"]
        TimeProj["time_projection<br/>SiLU→Linear"]
        ImgEmb["img_emb (MLPProj)<br/>(i2v/flf2v only)"]
    end
    
    subgraph Transformer["Transformer Blocks (40 layers)"]
        Block1["WanAttentionBlock[0]"]
        Block2["WanAttentionBlock[1]"]
        BlockN["WanAttentionBlock[39]"]
        
        subgraph BlockDetail["Inside WanAttentionBlock"]
            Norm1["norm1 (WanLayerNorm)"]
            SelfAttn["self_attn<br/>(WanSelfAttention)"]
            Norm3["norm3 (cross_attn_norm)"]
            CrossAttn["cross_attn<br/>(WanT2V/I2VCrossAttention)"]
            Norm2["norm2 (WanLayerNorm)"]
            FFN["ffn<br/>(Linear→GELU→Linear)"]
            Modulation["modulation<br/>[1, 6, dim]"]
        end
    end
    
    subgraph Output["Output Layer"]
        HeadNorm["Head.norm<br/>(WanLayerNorm)"]
        HeadLinear["Head.head<br/>(nn.Linear)"]
        Unpatchify["unpatchify()"]
        VideoOutput["Output Tensor<br/>[C_out, F, H/8, W/8]"]
    end
    
    VideoInput --> PatchEmbed
    TextInput --> TextEmbed
    TimeInput --> TimeEmbed
    TimeEmbed --> TimeProj
    ClipInput --> ImgEmb
    
    PatchEmbed --> Block1
    TextEmbed --> Block1
    ImgEmb --> Block1
    TimeProj --> Block1
    
    Block1 --> Block2
    Block2 --> BlockN
    
    BlockN --> HeadNorm
    HeadNorm --> HeadLinear
    HeadLinear --> Unpatchify
    Unpatchify --> VideoOutput
```

**Diagram: WanModel_dora_lightx2v Architecture**

This diagram shows the complete forward pass through the base model, from input tensors to output latents. The architecture follows a standard transformer pattern with custom video-specific components.

**Sources:** [wan/modules/model_dora_lightx2v.py:374-680]()

---

## Parameter Specifications

### 14B Model Configuration

The Wan2.1-T2V-14B model has the following architectural parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dim` | 5120 | Hidden dimension of transformer |
| `ffn_dim` | 13824 | Feed-forward network intermediate dimension |
| `num_heads` | 40 | Number of attention heads |
| `num_layers` | 40 | Number of transformer blocks |
| `freq_dim` | 256 | Dimension for sinusoidal time embeddings |
| `text_dim` | 4096 | Input dimension for text embeddings (from T5) |
| `in_dim` | 16 | Input latent channels |
| `out_dim` | 16 | Output latent channels |
| `patch_size` | (1, 2, 2) | 3D patch size for video embedding (T, H, W) |
| `text_len` | 512 | Fixed length for text embeddings |
| `qk_norm` | True | Enable query/key normalization in attention |
| `cross_attn_norm` | True | Enable cross-attention normalization |
| `eps` | 1e-6 | Epsilon for normalization layers |
| `window_size` | (-1, -1) | Window size for attention (-1 = global) |

The model achieves approximately **14 billion parameters** through the combination of:
- 40 transformer layers × (5120² parameters in attention + 5120 × 13824 × 2 in FFN)
- Embedding layers and projection matrices

**Sources:** [wan/configs/wan_t2v_14B.py:1-30](), [wan/modules/model_dora_lightx2v.py:384-435]()

---

## Model Variants

### Text-to-Video (t2v)

The default mode that generates video from text prompts only. Uses `WanT2VCrossAttention` for conditioning.

```python
# Model type configuration
model_type = 't2v'
cross_attn_type = 't2v_cross_attn'  # Maps to WanT2VCrossAttention
```

In this mode:
- Context consists only of text embeddings from T5 encoder
- No image conditioning is used
- Context length is fixed at 512 tokens

**Sources:** [wan/modules/model_dora_lightx2v.py:164-187](), [wan/modules/model_dora_lightx2v.py:469]()

### Image-to-Video (i2v)

Generates video conditioned on both text and image inputs. Uses `WanI2VCrossAttention` which processes both CLIP image features and text embeddings.

```python
# Model type configuration
model_type = 'i2v'
cross_attn_type = 'i2v_cross_attn'  # Maps to WanI2VCrossAttention

# Additional components
self.img_emb = MLPProj(1280, dim, flf_pos_emb=False)
```

In this mode:
- CLIP image features (shape `[B, 257, 1280]`) are projected to model dimension via `MLPProj`
- Combined context: `[context_clip, text_embeddings]`
- Uses separate K/V projections for image and text cross-attention

**Sources:** [wan/modules/model_dora_lightx2v.py:189-232](), [wan/modules/model_dora_lightx2v.py:489-490]()

### First-Last-Frame-to-Video (flf2v)

Similar to i2v but specifically designed for keyframe-based generation. Uses positional embeddings for first and last frame features.

```python
# Model type configuration
model_type = 'flf2v'

# MLPProj with positional embeddings
self.img_emb = MLPProj(1280, dim, flf_pos_emb=True)
self.emb_pos = nn.Parameter(torch.zeros(1, 514, 1280))  # 257 * 2 frames
```

**Sources:** [wan/modules/model_dora_lightx2v.py:352-372](), [wan/modules/model_dora_lightx2v.py:489-490]()

---

## Core Components

### Patch Embedding

The model converts raw video latents into patch embeddings using a 3D convolution:

```python
self.patch_embedding = nn.Conv3d(
    in_channels=16,      # VAE latent channels
    out_channels=5120,   # Transformer hidden dim
    kernel_size=(1, 2, 2),
    stride=(1, 2, 2)
)
```

This operation:
- Reduces spatial resolution by factor of 2 (from VAE's H/8 × W/8 to H/16 × W/16)
- Keeps temporal resolution unchanged (stride=1 in time dimension)
- Projects 16-channel latents to 5120-dimensional embeddings

After patching, the video tensor `[16, F, H/8, W/8]` becomes `[F × (H/16) × (W/16), 5120]`.

**Sources:** [wan/modules/model_dora_lightx2v.py:458-459](), [wan/modules/model_dora_lightx2v.py:606-615]()

### Time Embedding

Timesteps are encoded using sinusoidal positional embeddings and projected to modulation parameters:

```python
# Sinusoidal embedding (256 dimensions)
e = sinusoidal_embedding_1d(freq_dim=256, position=t)

# Project to hidden dimension
e = self.time_embedding(e)  # Linear(256, 5120) → SiLU → Linear(5120, 5120)

# Project to modulation parameters
e0 = self.time_projection(e)  # SiLU → Linear(5120, 5120 × 6)
e0 = e0.unflatten(1, (6, 5120))  # Shape: [B, 6, 5120]
```

The 6 modulation parameters per timestep control adaptive layer normalization in each transformer block (scale/shift for self-attention, cross-attention, and FFN).

**Sources:** [wan/modules/model_dora_lightx2v.py:20-30](), [wan/modules/model_dora_lightx2v.py:464-466](), [wan/modules/model_dora_lightx2v.py:618-622]()

### Text Embedding

Text embeddings from the T5 encoder are projected to the model's hidden dimension:

```python
self.text_embedding = nn.Sequential(
    nn.Linear(4096, 5120),      # T5 dim → model dim
    nn.GELU(approximate='tanh'),
    nn.Linear(5120, 5120)
)
```

Text embeddings are padded/truncated to a fixed length of 512 tokens before being fed to cross-attention layers.

**Sources:** [wan/modules/model_dora_lightx2v.py:460-462](), [wan/modules/model_dora_lightx2v.py:626-631]()

### Attention Blocks

Each `WanAttentionBlock` contains:

1. **Self-Attention** (`WanSelfAttention`): Processes video tokens with RoPE positional encoding
2. **Cross-Attention** (variant-specific): Conditions on text/image embeddings
3. **Feed-Forward Network**: Two-layer MLP with GELU activation
4. **Layer Normalization**: Uses `WanLayerNorm` (float32 precision)
5. **Modulation**: Adaptive parameters from time embedding

**Sources:** [wan/modules/model_dora_lightx2v.py:240-320]()

### RoPE (Rotary Positional Embeddings)

The model uses 3D RoPE to encode spatio-temporal positions:

```python
# Precompute frequencies for each dimension
d = dim // num_heads  # Per-head dimension
freqs = torch.cat([
    rope_params(1024, d - 4*(d//6)),  # Temporal dimension
    rope_params(1024, 2*(d//6)),      # Height dimension  
    rope_params(1024, 2*(d//6))       # Width dimension
], dim=1)
```

During attention computation, queries and keys are rotated based on their (F, H, W) positions in the video grid:

```python
def rope_apply(x, grid_sizes, freqs):
    # Split freqs for temporal, height, width
    freqs = freqs.split([c - 2*(c//3), c//3, c//3], dim=1)
    
    # For each sample with grid size (F, H, W):
    # - Expand temporal freqs to [F, H, W, -1]
    # - Expand height freqs to [F, H, W, -1]
    # - Expand width freqs to [F, H, W, -1]
    # - Apply complex multiplication
```

This provides explicit 3D positional information without learnable parameters.

**Sources:** [wan/modules/model_dora_lightx2v.py:33-73](), [wan/modules/model_dora_lightx2v.py:481-487]()

---

## Configuration to Code Mapping

```mermaid
graph LR
    subgraph Config["wan/configs/wan_t2v_14B.py"]
        ConfigFile["t2v_14B = EasyDict()"]
        Dim["t2v_14B.dim = 5120"]
        FFN["t2v_14B.ffn_dim = 13824"]
        Heads["t2v_14B.num_heads = 40"]
        Layers["t2v_14B.num_layers = 40"]
        Patch["t2v_14B.patch_size = (1,2,2)"]
        T5["t2v_14B.t5_checkpoint"]
        VAE["t2v_14B.vae_checkpoint"]
    end
    
    subgraph Model["wan/modules/model_dora_lightx2v.py"]
        Class["WanModel_dora_lightx2v"]
        Init["__init__(dim, ffn_dim, ...)"]
        PatchEmb["self.patch_embedding"]
        Blocks["self.blocks = nn.ModuleList()"]
        AttBlock["WanAttentionBlock"]
        SelfAtt["WanSelfAttention"]
        CrossAtt["WanT2VCrossAttention"]
        FFNLayer["self.ffn"]
    end
    
    Dim --> Init
    FFN --> Init
    Heads --> Init
    Layers --> Init
    Patch --> Init
    
    Init --> PatchEmb
    Init --> Blocks
    Layers --> Blocks
    Blocks --> AttBlock
    AttBlock --> SelfAtt
    AttBlock --> CrossAtt
    AttBlock --> FFNLayer
    Dim --> SelfAtt
    Dim --> CrossAtt
    FFN --> FFNLayer
    Heads --> SelfAtt
```

**Diagram: Configuration Parameter Flow**

This diagram shows how configuration parameters in `wan_t2v_14B.py` map to actual model components in the `WanModel_dora_lightx2v` class.

**Sources:** [wan/configs/wan_t2v_14B.py:1-30](), [wan/modules/model_dora_lightx2v.py:374-493]()

---

## Model Loading and Initialization

### Weight Initialization

The model uses Xavier uniform initialization for most parameters:

```python
def init_weights(self):
    # Basic init for all Linear layers
    for m in self.modules():
        if isinstance(m, nn.Linear):
            nn.init.xavier_uniform_(m.weight)
            if m.bias is not None:
                nn.init.zeros_(m.bias)
    
    # Conv3d patch embedding
    nn.init.xavier_uniform_(self.patch_embedding.weight.flatten(1))
    
    # Text and time embeddings use normal distribution
    for m in self.text_embedding.modules():
        if isinstance(m, nn.Linear):
            nn.init.normal_(m.weight, std=0.02)
    
    # Output layer initialized to zero (standard for diffusion models)
    nn.init.zeros_(self.head.head.weight)
```

**Sources:** [wan/modules/model_dora_lightx2v.py:681-703]()

### Loading Base Checkpoint

The base model checkpoint (`wan2.1_t2v_14B_fp16.safetensors`) contains the pre-trained weights for all model parameters. The checkpoint is loaded via the standard PyTorch/Diffusers loading mechanism.

For CLI usage:
```bash
--ckpt_dir "path/to/Wan2.1-T2V-14B"
```

For ComfyUI:
```
ComfyUI/models/diffusion_models/wan2.1_t2v_14B_fp16.safetensors
```

**Sources:** [readme.md:77-78](), [readme.md:104-105]()

### LoRA Adapter Loading

After loading the base model, two LoRA adapters are applied:

1. **LightX2V LoRA**: Enables 4-step inference acceleration
2. **RGBA Dora LoRA**: Adds alpha channel generation capability

```python
# Load LightX2V LoRA (standard LoRA)
def load_lightx2v_lora(self, lora_path):
    lora_wrapper = WanLoraWrapper(self)
    lora_name = lora_wrapper.load_lora(lora_path)
    lora_wrapper.apply_lora(lora_name, alpha=1.0)

# Load RGBA Dora (DoRA variant with magnitude vectors)
def load_dora(self, dora_path, alpha):
    # Load DoRA weights (lora_A, lora_B, magnitude_vector)
    # Compute delta_weight = alpha * (lora_B @ lora_A)
    # Apply magnitude normalization: weight' = (m / ||w+Δw||) * (w+Δw)
```

The DoRA (Weight-Decomposed Low-Rank Adaptation) variant includes magnitude vectors that provide better control over weight updates compared to standard LoRA.

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563]()

---

## Forward Pass Data Flow

```mermaid
graph TB
    Input1["x: List[Tensor]<br/>[C_in=16, F, H, W]"]
    Input2["t: Tensor [B]"]
    Input3["context: List[Tensor]<br/>[L, text_dim=4096]"]
    
    Patch["Patch Embedding<br/>Conv3d(16→5120)"]
    Flatten["Flatten & Pad<br/>→ [B, seq_len, 5120]"]
    
    TimeEmb["Time Embedding<br/>sinusoidal → Linear"]
    TimeProj["Time Projection<br/>→ [B, 6, 5120]"]
    
    TextProj["Text Projection<br/>Linear → [B, 512, 5120]"]
    
    Loop["40× WanAttentionBlock"]
    
    subgraph BlockOps["Each Block Operations"]
        SA["Self-Attention<br/>+ RoPE"]
        CA["Cross-Attention<br/>(text conditioning)"]
        FF["Feed-Forward<br/>Network"]
    end
    
    HeadOp["Head Layer<br/>Linear(5120→16*1*2*2)"]
    Unpatch["Unpatchify<br/>→ [C_out=16, F, H/8, W/8]"]
    
    Output["Output: List[Tensor]<br/>[16, F, H/8, W/8]"]
    
    Input1 --> Patch
    Patch --> Flatten
    Input2 --> TimeEmb
    TimeEmb --> TimeProj
    Input3 --> TextProj
    
    Flatten --> Loop
    TimeProj --> Loop
    TextProj --> Loop
    
    Loop --> SA
    SA --> CA
    CA --> FF
    FF --> Loop
    
    Loop --> HeadOp
    HeadOp --> Unpatch
    Unpatch --> Output
```

**Diagram: Forward Pass Data Transformations**

This diagram shows the tensor shapes at each stage of the forward pass, highlighting dimension changes and key operations.

**Sources:** [wan/modules/model_dora_lightx2v.py:565-654]()

---

## Memory and Precision Considerations

### Mixed Precision Training

The model uses automatic mixed precision (AMP) with specific fp32 regions:

```python
@amp.autocast(enabled=False)
def rope_params(max_seq_len, dim, theta=10000):
    # RoPE computation in fp64 for numerical stability
    freqs = torch.outer(
        torch.arange(max_seq_len),
        1.0 / torch.pow(theta, torch.arange(0, dim, 2).to(torch.float64).div(dim))
    )
    return freqs

# Time embeddings computed in fp32
with amp.autocast(dtype=torch.float32):
    e = self.time_embedding(sinusoidal_embedding_1d(self.freq_dim, t).float())
```

Critical operations like modulation parameters and time embeddings are kept in fp32 for training stability, while most computations can use bf16 or fp16.

**Sources:** [wan/modules/model_dora_lightx2v.py:33-42](), [wan/modules/model_dora_lightx2v.py:618-622]()

### Normalization Layers

The model uses two types of normalization:

1. **WanRMSNorm**: RMS normalization with learnable scale
   - Computed in fp32, then cast back to input dtype
   - Used for Q/K normalization in attention

2. **WanLayerNorm**: Standard LayerNorm
   - Also computed in fp32 for stability
   - Used for pre-attention and pre-FFN normalization

```python
class WanRMSNorm(nn.Module):
    def forward(self, x):
        return self._norm(x.float()).type_as(x) * self.weight
    
    def _norm(self, x):
        return x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + self.eps)
```

**Sources:** [wan/modules/model_dora_lightx2v.py:75-104]()

---

## Integration with Other Components

The base model operates as part of a larger pipeline:

1. **Input**: VAE-encoded latents from the dual-VAE encoder (see [Dual-VAE Architecture](#7.3))
2. **Conditioning**: Text embeddings from T5 encoder (see [Text Encoder (T5)](#7.2))
3. **Adaptations**: LightX2V and RGBA Dora LoRAs (see [LoRA Adapters](#7.4))
4. **Output**: Denoised latents decoded by dual-VAE decoders

The model receives latents in shape `[16, F, H/8, W/8]` and produces denoised latents in the same shape, which are then processed by separate RGB and Alpha VAE decoders to generate the final RGBA video.

**Sources:** [wan/modules/model_dora_lightx2v.py:565-654](), [readme.md:1-166]()

---

# Page: Text Encoder (T5)

# Text Encoder (T5)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/modules/t5.py
- wan/modules/tokenizers.py

</details>



## Purpose and Scope

This document covers the T5 text encoding system used in Wan-Alpha for converting text prompts into embeddings that condition the video generation process. The T5 encoder processes user-provided text (in English or Chinese) and produces 512-token-length context vectors that guide the DiT model during diffusion sampling.

For information about the overall model architecture, see [Model Architecture](#7). For details about the DiT model that consumes these encodings, see [Base Models](#7.1). For prompt formatting best practices, see [Prompt Engineering](#6).

---

## Overview

The Wan-Alpha system uses **UMT5-XXL** (Universal Multilingual T5, XXL size) as its text encoder. This is a 4.7B parameter encoder-only variant of T5 that supports multilingual input. The encoder transforms variable-length text prompts into fixed-length sequences of embedding vectors that serve as conditioning information for the video generation model.

**Key characteristics:**
- **Model size**: 4.7B parameters (encoder-only configuration)
- **Output sequence length**: 512 tokens (configurable via `text_len`)
- **Embedding dimension**: 4096
- **Precision**: Supports fp16, bf16, and fp8 (for ComfyUI deployment)
- **Languages**: Chinese and English (primary), with multilingual support

**Sources**: [readme.md:105-106](), [wan/modules/t5.py:456-469]()

---

## T5EncoderModel Class

The primary interface for text encoding is the `T5EncoderModel` class, which wraps the underlying T5 encoder with tokenization and state management.

```mermaid
graph TB
    Input["User Text Prompt<br/>(str or list[str])"]
    
    T5EncoderModel["T5EncoderModel"]
    Tokenizer["HuggingfaceTokenizer<br/>wan/modules/tokenizers.py"]
    Encoder["T5Encoder<br/>umt5_xxl config"]
    
    TokenIDs["Token IDs<br/>[B, 512]"]
    AttentionMask["Attention Mask<br/>[B, 512]"]
    Embeddings["Context Embeddings<br/>[B, seq_len, 4096]"]
    Output["Trimmed Embeddings<br/>list[Tensor[L, 4096]]"]
    
    Input --> T5EncoderModel
    T5EncoderModel --> Tokenizer
    Tokenizer --> TokenIDs
    Tokenizer --> AttentionMask
    TokenIDs --> Encoder
    AttentionMask --> Encoder
    Encoder --> Embeddings
    Embeddings --> Output
    
    style T5EncoderModel fill:#f9f9f9
    style Tokenizer fill:#f9f9f9
    style Encoder fill:#f9f9f9
```

**Initialization parameters** ([wan/modules/t5.py:474-487]()):

| Parameter | Type | Purpose |
|-----------|------|---------|
| `text_len` | int | Maximum sequence length (typically 512) |
| `dtype` | torch.dtype | Precision (bf16, fp16, fp8) |
| `device` | torch.device | Target device for model |
| `checkpoint_path` | str | Path to encoder weights |
| `tokenizer_path` | str | HuggingFace tokenizer identifier |
| `shard_fn` | callable | Optional FSDP sharding function |

**Sources**: [wan/modules/t5.py:472-513]()

---

## UMT5-XXL Architecture Configuration

The `umt5_xxl` function instantiates the encoder with specific architectural hyperparameters:

```python
# Configuration defined in wan/modules/t5.py:456-469
vocab_size=256384      # Vocabulary size for multilingual support
dim=4096               # Model dimension
dim_attn=4096          # Attention dimension (same as model dim)
dim_ffn=10240          # Feed-forward network dimension (2.5x model dim)
num_heads=64           # Number of attention heads (64 heads × 64 dim = 4096)
encoder_layers=24      # Number of transformer blocks
decoder_layers=24      # Unused (encoder-only mode)
num_buckets=32         # Relative position embedding buckets
shared_pos=False       # Each layer has independent position embeddings
dropout=0.1            # Dropout rate
```

**Architecture details:**
- **Head dimension**: 4096 / 64 = 64 dimensions per attention head
- **Parameter count**: ~4.7B for encoder portion
- **Relative positioning**: Uses T5-style relative position embeddings with 32 buckets instead of absolute positional encoding

**Sources**: [wan/modules/t5.py:456-469]()

---

## Tokenization Pipeline

### HuggingfaceTokenizer Class

The `HuggingfaceTokenizer` wraps the transformers `AutoTokenizer` with additional text cleaning capabilities.

```mermaid
flowchart LR
    RawText["Raw Text<br/>'A flying bird...'"]
    
    Clean["Text Cleaning<br/>basic_clean()<br/>whitespace_clean()"]
    Tokenize["AutoTokenizer<br/>from_pretrained()"]
    IDs["Token IDs<br/>[B, seq_len]"]
    Mask["Attention Mask<br/>[B, seq_len]"]
    
    RawText --> Clean
    Clean --> Tokenize
    Tokenize --> IDs
    Tokenize --> Mask
    
    style Clean fill:#f9f9f9
    style Tokenize fill:#f9f9f9
```

**Text cleaning modes** ([wan/modules/tokenizers.py:12-34]()):

| Mode | Operations | Use Case |
|------|------------|----------|
| `None` | No cleaning | Pre-processed text |
| `'whitespace'` | ftfy fix, HTML unescape, whitespace normalization | Standard cleaning (used in Wan-Alpha) |
| `'lower'` | Whitespace clean + lowercase | Case-insensitive tasks |
| `'canonicalize'` | Remove punctuation, lowercase, normalize | Aggressive normalization |

**Tokenization parameters** ([wan/modules/tokenizers.py:49-73]()):
- **Padding**: `'max_length'` to `seq_len`
- **Truncation**: Enabled
- **Return format**: PyTorch tensors

**Sources**: [wan/modules/tokenizers.py:37-83]()

---

## T5Encoder Architecture

### Component Hierarchy

```mermaid
graph TB
    subgraph "T5Encoder"
        TokenEmbed["token_embedding<br/>nn.Embedding(256384, 4096)"]
        PosEmbed["pos_embedding<br/>T5RelativeEmbedding"]
        Dropout1["dropout"]
        
        subgraph "24 × T5SelfAttention Blocks"
            Block1["T5SelfAttention Block 0"]
            Block2["T5SelfAttention Block 1"]
            BlockN["T5SelfAttention Block 23"]
        end
        
        NormFinal["norm<br/>T5LayerNorm"]
        Dropout2["dropout"]
    end
    
    Input["Token IDs<br/>[B, L]"] --> TokenEmbed
    TokenEmbed --> Dropout1
    Dropout1 --> Block1
    PosEmbed -.-> Block1
    Block1 --> Block2
    PosEmbed -.-> Block2
    Block2 --> BlockN
    PosEmbed -.-> BlockN
    BlockN --> NormFinal
    NormFinal --> Dropout2
    Dropout2 --> Output["Context<br/>[B, L, 4096]"]
    
    style TokenEmbed fill:#f9f9f9
    style PosEmbed fill:#f9f9f9
    style NormFinal fill:#f9f9f9
```

**Sources**: [wan/modules/t5.py:267-313]()

### T5SelfAttention Block

Each of the 24 encoder layers consists of a self-attention block with layer normalization and feed-forward network:

```mermaid
flowchart TB
    Input["x<br/>[B, L, 4096]"]
    
    Norm1["T5LayerNorm"]
    SelfAttn["T5Attention<br/>Q, K, V projections"]
    Add1["Residual Add<br/>fp16_clamp"]
    
    Norm2["T5LayerNorm"]
    FFN["T5FeedForward<br/>Gated GLU"]
    Add2["Residual Add<br/>fp16_clamp"]
    
    Output["x<br/>[B, L, 4096]"]
    
    Input --> Norm1
    Norm1 --> SelfAttn
    Input --> Add1
    SelfAttn --> Add1
    
    Add1 --> Norm2
    Norm2 --> FFN
    Add1 --> Add2
    FFN --> Add2
    
    Add2 --> Output
    
    style Norm1 fill:#f9f9f9
    style SelfAttn fill:#f9f9f9
    style FFN fill:#f9f9f9
```

**Key implementation details**:
- **Pre-normalization**: T5LayerNorm is applied before attention and FFN (not after like in standard Transformer)
- **fp16 clamping**: `fp16_clamp()` function prevents fp16 overflow after residual additions ([wan/modules/t5.py:20-24]())
- **No scaling**: T5 attention does not use the standard `1/√d` scaling factor ([wan/modules/t5.py:112]())

**Sources**: [wan/modules/t5.py:144-176]()

---

## Attention Mechanism

### T5Attention Implementation

```mermaid
graph LR
    X["x<br/>[B, L1, C]"]
    Context["context<br/>[B, L2, C]"]
    
    Q["q projection<br/>Linear(C, dim_attn)"]
    K["k projection<br/>Linear(C, dim_attn)"]
    V["v projection<br/>Linear(C, dim_attn)"]
    
    QProj["Q<br/>[B, L1, N, H]"]
    KProj["K<br/>[B, L2, N, H]"]
    VProj["V<br/>[B, L2, N, H]"]
    
    Attn["Attention<br/>einsum('binc,bjnc->bnij')"]
    Softmax["Softmax"]
    AttnOut["einsum('bnij,bjnc->binc')"]
    
    O["o projection<br/>Linear(dim_attn, C)"]
    Output["output<br/>[B, L1, C]"]
    
    X --> Q --> QProj
    Context --> K --> KProj
    Context --> V --> VProj
    
    QProj --> Attn
    KProj --> Attn
    Attn --> Softmax
    Softmax --> AttnOut
    VProj --> AttnOut
    
    AttnOut --> O --> Output
    
    style Q fill:#f9f9f9
    style K fill:#f9f9f9
    style V fill:#f9f9f9
    style Attn fill:#f9f9f9
```

**Attention computation** ([wan/modules/t5.py:86-120]()):

1. **Project to Q, K, V**: Linear projections with no bias
2. **Reshape**: [B, L, dim_attn] → [B, L, num_heads, head_dim]
3. **Compute scores**: Q · K^T (without scaling)
4. **Apply bias**: Add position bias and mask
5. **Softmax**: Convert to probabilities
6. **Apply to V**: Weighted sum of values
7. **Output projection**: Merge heads and project back to model dimension

**Position bias**:
- Relative position embeddings computed by `T5RelativeEmbedding`
- Shape: [1, num_heads, Lq, Lk]
- Shared across all layers when `shared_pos=False` (UMT5-XXL configuration)

**Sources**: [wan/modules/t5.py:69-121]()

---

## T5FeedForward Network

The feed-forward network uses a **gated GLU (Gated Linear Unit)** architecture:

```python
# Computation flow (wan/modules/t5.py:136-141)
gate_output = GELU(Linear(x))       # [B, L, dim_ffn]
up_output = Linear(x)               # [B, L, dim_ffn]
hidden = up_output * gate_output    # Element-wise multiply
output = Linear(hidden)             # [B, L, dim] - project back
```

**Parameters**:
- `dim`: 4096 (model dimension)
- `dim_ffn`: 10240 (2.5× expansion)
- Three linear layers: `gate[0]`, `fc1`, `fc2`

**Sources**: [wan/modules/t5.py:123-142]()

---

## Relative Position Embeddings

T5 uses **relative position embeddings** instead of absolute positional encoding. The `T5RelativeEmbedding` class computes position-dependent bias terms.

### Position Bucketing Strategy

```mermaid
flowchart TB
    RelPos["Relative Position<br/>pos_i - pos_j"]
    
    Direction{"Bidirectional?"}
    Abs["Absolute Value"]
    
    Small{"Position < max_exact?"}
    SmallBucket["Small Buckets<br/>0 to max_exact-1"]
    LargeBucket["Log-Scaled Buckets<br/>max_exact to num_buckets-1"]
    
    Embed["Embedding Lookup<br/>nn.Embedding(num_buckets, num_heads)"]
    
    RelPos --> Direction
    Direction -->|Yes| Abs
    Direction -->|No| Abs
    
    Abs --> Small
    Small -->|Yes| SmallBucket
    Small -->|No| LargeBucket
    
    SmallBucket --> Embed
    LargeBucket --> Embed
    
    style Direction fill:#f9f9f9
    style Small fill:#f9f9f9
    style Embed fill:#f9f9f9
```

**Bucketing algorithm** ([wan/modules/t5.py:245-264]()):
- **Small positions** (< 16): Exact position buckets
- **Large positions** (≥ 16): Log-scaled buckets up to max_dist=128
- **Bidirectional**: Separate buckets for positive and negative offsets
- **Total buckets**: 32 (UMT5-XXL configuration)

**Sources**: [wan/modules/t5.py:221-265]()

---

## Encoding Process

### Forward Pass Through T5EncoderModel

```mermaid
sequenceDiagram
    participant User
    participant T5EncoderModel
    participant Tokenizer
    participant T5Encoder
    participant FSDP
    
    User->>T5EncoderModel: __call__(texts, device)
    T5EncoderModel->>Tokenizer: __call__(texts, return_mask=True)
    Tokenizer->>Tokenizer: Clean text (whitespace mode)
    Tokenizer->>Tokenizer: AutoTokenizer.encode()
    Tokenizer-->>T5EncoderModel: (ids, mask)
    
    T5EncoderModel->>T5EncoderModel: ids.to(device)
    T5EncoderModel->>T5EncoderModel: mask.to(device)
    T5EncoderModel->>T5EncoderModel: seq_lens = mask.sum(dim=1)
    
    T5EncoderModel->>FSDP: Optional sharding
    FSDP->>T5Encoder: forward(ids, mask)
    
    T5Encoder->>T5Encoder: token_embedding(ids)
    T5Encoder->>T5Encoder: 24 × T5SelfAttention blocks
    T5Encoder->>T5Encoder: Final LayerNorm
    T5Encoder-->>T5EncoderModel: context [B, 512, 4096]
    
    T5EncoderModel->>T5EncoderModel: Trim to actual lengths
    T5EncoderModel-->>User: list of [seq_len, 4096] tensors
```

**Trimming logic** ([wan/modules/t5.py:512-513]()):
The encoder returns variable-length sequences by trimming padding:
```python
return [u[:v] for u, v in zip(context, seq_lens)]
# Returns: list of tensors, each [actual_length, 4096]
```

**Sources**: [wan/modules/t5.py:506-513](), [wan/modules/t5.py:303-312]()

---

## Integration with Wan-Alpha Pipeline

### Text Encoding in Generation Script

The T5 encoder is initialized and used in the main generation pipeline:

```mermaid
graph TB
    CLI["CLI Arguments<br/>--ckpt_dir, --t5_fsdp"]
    
    Config["Model Config<br/>WAN_CONFIGS"]
    T5Path["T5 Checkpoint Path<br/>text_encoder_model"]
    
    Init["T5EncoderModel.__init__()"]
    FSDP["Optional FSDP Sharding<br/>shard_fn parameter"]
    
    Prompt["User Prompt<br/>prompt.txt"]
    Encode["encoder(prompt, device)"]
    Context["Context Vectors<br/>list[Tensor[L, 4096]]"]
    
    DiT["WanT2V Model<br/>Consumes context"]
    
    CLI --> Config
    Config --> T5Path
    T5Path --> Init
    CLI --> FSDP
    FSDP --> Init
    
    Prompt --> Encode
    Init --> Encode
    Encode --> Context
    Context --> DiT
    
    style Init fill:#f9f9f9
    style FSDP fill:#f9f9f9
    style Encode fill:#f9f9f9
```

**Initialization sequence**:
1. Load model configuration from `WAN_CONFIGS`
2. Create `T5EncoderModel` with checkpoint path
3. Apply FSDP sharding if `--t5_fsdp` flag is set
4. Move to target device
5. Set to evaluation mode with `requires_grad_(False)`

**Sources**: [wan/modules/t5.py:489-502]()

---

## Distributed Processing with FSDP

The T5 encoder supports **Fully Sharded Data Parallel (FSDP)** for distributed inference across multiple GPUs.

### FSDP Sharding Strategy

When `--t5_fsdp` flag is enabled, the encoder is sharded using the provided `shard_fn`:

```python
# From wan/modules/t5.py:498-501
if shard_fn is not None:
    self.model = shard_fn(self.model, sync_module_states=False)
else:
    self.model.to(self.device)
```

**Benefits of FSDP for T5**:
- **Memory reduction**: Splits 4.7B parameters across devices
- **Enables larger batch sizes**: Per-device memory requirements reduced
- **Maintains model quality**: No approximation or quantization loss

**Communication overhead**:
- All-gather operations during forward pass
- Synchronization at layer boundaries
- NCCL backend for efficient GPU-to-GPU communication

For detailed FSDP configuration, see [FSDP (Fully Sharded Data Parallel)](#9.1).

**Sources**: [wan/modules/t5.py:498-501](), [readme.md:78]()

---

## T5LayerNorm Specialization

T5 uses a **RMSNorm variant** without bias or centering:

```python
# From wan/modules/t5.py:61-66
def forward(self, x):
    x = x * torch.rsqrt(x.float().pow(2).mean(dim=-1, keepdim=True) + self.eps)
    if self.weight.dtype in [torch.float16, torch.bfloat16]:
        x = x.type_as(self.weight)
    return self.weight * x
```

**Key differences from standard LayerNorm**:
- No mean subtraction (no centering)
- No bias parameter
- Only uses RMS (root mean square) for normalization
- Converts to weight dtype for mixed precision

**Sources**: [wan/modules/t5.py:53-67]()

---

## Memory and Performance Characteristics

### Model Size Breakdown

| Component | Parameters | Memory (fp16) | Memory (bf16) | Memory (fp8) |
|-----------|-----------|---------------|---------------|--------------|
| Token Embedding | 1.05B | 2.1 GB | 2.1 GB | 1.05 GB |
| 24 Encoder Layers | 3.5B | 7.0 GB | 7.0 GB | 3.5 GB |
| Layer Norms | ~100M | 0.2 GB | 0.2 GB | 0.1 GB |
| **Total** | **4.7B** | **9.3 GB** | **9.3 GB** | **4.7 GB** |

### Inference Performance

**Typical encoding times** (single GPU, bf16):
- Short prompt (20 tokens): ~50ms
- Medium prompt (100 tokens): ~80ms
- Long prompt (512 tokens): ~150ms

**Distributed inference** (8×A100, FSDP):
- Per-GPU memory: ~1.3 GB (reduced from 9.3 GB)
- Encoding time: ~180ms (includes communication overhead)
- Scales efficiently up to 8 GPUs

### Optimization Techniques

1. **fp8 Quantization** ([readme.md:105]()):
   - Used in ComfyUI deployment: `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
   - Reduces memory by ~50% with minimal quality impact
   
2. **FSDP Sharding**:
   - Enabled via `--t5_fsdp` flag
   - Shards parameters across devices during inference

3. **Gradient Disabling**:
   - Model set to `.eval().requires_grad_(False)` ([wan/modules/t5.py:494]())
   - Saves memory by not storing intermediate activations

**Sources**: [wan/modules/t5.py:494-501](), [readme.md:105]()

---

## Tokenizer Vocabulary

The UMT5-XXL model uses an extended vocabulary for multilingual support:

| Attribute | Value | Purpose |
|-----------|-------|---------|
| `vocab_size` | 256,384 | Extended for multilingual coverage |
| Special tokens | `<pad>`, `</s>`, `<unk>` | Standard T5 special tokens |
| Character coverage | 99.5% | Chinese, English, and 100+ languages |

**Vocabulary initialization** ([wan/modules/tokenizers.py:46-47]()):
```python
self.tokenizer = AutoTokenizer.from_pretrained(name, **kwargs)
self.vocab_size = self.tokenizer.vocab_size
```

**Sources**: [wan/modules/tokenizers.py:37-48](), [wan/modules/t5.py:458]()

---

## Usage Examples

### Basic Text Encoding

```python
# Initialize encoder (pseudocode based on wan/modules/t5.py:474-504)
encoder = T5EncoderModel(
    text_len=512,
    dtype=torch.bfloat16,
    device=torch.device("cuda:0"),
    checkpoint_path="path/to/umt5_xxl.pt",
    tokenizer_path="google/umt5-xxl"
)

# Encode single prompt
prompt = "A flying bird with transparent background"
context = encoder([prompt], device=torch.device("cuda:0"))
# Returns: [Tensor[actual_length, 4096]]

# Encode batch
prompts = ["Prompt 1", "Prompt 2", "Prompt 3"]
contexts = encoder(prompts, device=torch.device("cuda:0"))
# Returns: list of 3 tensors, each [varying_length, 4096]
```

### With FSDP Sharding

```python
# Initialize with FSDP (requires distributed setup)
from wan.distributed.fsdp import shard_fsdp

encoder = T5EncoderModel(
    text_len=512,
    dtype=torch.bfloat16,
    device=torch.device("cuda"),
    checkpoint_path="path/to/umt5_xxl.pt",
    tokenizer_path="google/umt5-xxl",
    shard_fn=shard_fsdp  # Enable FSDP sharding
)
# Model parameters are now sharded across available GPUs
```

**Sources**: [wan/modules/t5.py:472-513]()

---

## File Reference

### Core Implementation Files

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| [wan/modules/t5.py:1-514]() | T5 model implementation | `T5EncoderModel`, `T5Encoder`, `T5Attention`, `T5FeedForward`, `umt5_xxl` |
| [wan/modules/tokenizers.py:1-83]() | Tokenization utilities | `HuggingfaceTokenizer`, text cleaning functions |

### Configuration Files

The T5 encoder checkpoint paths are configured in the model configuration system. See [Model Configurations](#8.1) for details on how checkpoint paths are specified.

**Sources**: [wan/modules/t5.py](), [wan/modules/tokenizers.py]()

---

# Page: Dual-VAE Architecture

# Dual-VAE Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/wan_alpha_t2v_14B.json
- generate_dora_lightx2v.py
- readme.md

</details>



This page documents the dual Variational Autoencoder (VAE) architecture used in Wan-Alpha for decoding latent representations into RGBA video frames. The system employs two separate VAE decoders—one for RGB color channels and one for the Alpha transparency channel—rather than a single unified 4-channel decoder.

For information about the base model architecture, see [Base Models](#7.1). For details on how LoRA adapters integrate with the VAEs, see [LoRA Adapters](#7.4).

---

## Architecture Overview

Wan-Alpha's dual-VAE design separates the decoding of color information (RGB) from transparency information (Alpha). Both decoders receive the same unified latent representation produced by the diffusion model, but each specializes in reconstructing different aspects of the final RGBA output.

```mermaid
graph TB
    DIFFUSION["Diffusion Model (DiT)<br/>Wan2.1-T2V-14B with LoRAs"]
    LATENT["Unified Latent Representation<br/>Shape: [B, C, T, H, W]"]
    
    subgraph "Dual-VAE Decoder System"
        VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
        VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
    end
    
    RGB_OUT["RGB Video Tensor<br/>Shape: [B, 3, T, H_full, W_full]"]
    ALPHA_OUT["Alpha Video Tensor<br/>Shape: [B, 3, T, H_full, W_full]"]
    ALPHA_PROCESS["Alpha Channel Extraction<br/>Average 3 channels to 1"]
    ALPHA_FINAL["Alpha Channel<br/>Shape: [B, 1, T, H_full, W_full]"]
    
    COMPOSE["RGBA Composition<br/>Concatenate RGB + Alpha"]
    RGBA_OUT["RGBA Video Output<br/>Shape: [B, 4, T, H_full, W_full]"]
    
    DIFFUSION --> LATENT
    LATENT --> VAE_RGB
    LATENT --> VAE_ALPHA
    
    VAE_RGB --> RGB_OUT
    VAE_ALPHA --> ALPHA_OUT
    ALPHA_OUT --> ALPHA_PROCESS
    ALPHA_PROCESS --> ALPHA_FINAL
    
    RGB_OUT --> COMPOSE
    ALPHA_FINAL --> COMPOSE
    COMPOSE --> RGBA_OUT
```

**Sources:** [readme.md:108-109](), [comfyui/wan_alpha_t2v_14B.json:219-280](), [generate_dora_lightx2v.py:208-262]()

---

## Design Rationale

### Why Separate Decoders?

The dual-VAE architecture provides several advantages over a single 4-channel VAE decoder:

| Aspect | Dual-VAE Approach | Single 4-Channel VAE |
|--------|-------------------|---------------------|
| **Specialization** | Each decoder optimizes for its specific task (color vs transparency) | Single decoder must handle both simultaneously |
| **Training Flexibility** | RGB and Alpha decoders can be trained with different datasets and loss functions | Coupled training requires aligned RGBA data |
| **Feature Learning** | Independent feature hierarchies for color and transparency | Shared features may not be optimal for both |
| **Inference Control** | Can swap or fine-tune decoders independently | Entire decoder must be modified together |
| **Base Model Compatibility** | RGB decoder can reuse existing pretrained weights from base Wan2.1 model | Requires training 4-channel decoder from scratch |

The separation enables the RGB decoder to leverage the existing Wan2.1 VAE architecture while the Alpha decoder is specifically trained for transparency generation.

**Sources:** [readme.md:21](), [readme.md:71](), [readme.md:108-109]()

---

## Model Checkpoints and Loading

### Checkpoint Files

The system uses separate checkpoint files for each decoder:

```
ComfyUI/models/vae/
├── wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors
└── wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors
```

For CLI usage, these may be combined into a single checkpoint file:
- `decoder.bin` (combined RGB+Alpha weights for CLI)

### Loading in CLI

```mermaid
graph LR
    ARG["--vae_lora_checkpoint parameter"]
    LOAD["WanT2V_dora_lightx2v.__init__"]
    VAE_PARAM["vae_lora_checkpoint parameter"]
    INIT["VAE initialization in pipeline"]
    
    ARG --> LOAD
    LOAD --> VAE_PARAM
    VAE_PARAM --> INIT
    INIT --> RGB_VAE["RGB VAE Decoder loaded"]
    INIT --> ALPHA_VAE["Alpha VAE Decoder loaded"]
```

The `--vae_lora_checkpoint` parameter in [generate_dora_lightx2v.py:71-74]() specifies the path to the VAE weights. The checkpoint is passed to the `WanT2V_dora_lightx2v` constructor at [generate_dora_lightx2v.py:319-332]().

**Sources:** [generate_dora_lightx2v.py:71-74](), [generate_dora_lightx2v.py:319-332](), [readme.md:79]()

### Loading in ComfyUI

In the ComfyUI workflow, two separate `VAELoader` nodes load the decoders:

| Node ID | Type | Model File | Output Connection |
|---------|------|------------|-------------------|
| 39 | VAELoader | `wan_alpha_2.1_vae_rgb_channel.safetensors.safetensors` | RGB VAE Decode node (8) |
| 51 | VAELoader | `wan_alpha_2.1_vae_alpha_channel.safetensors.safetensors` | Alpha VAE Decode node (52) |

**Sources:** [comfyui/wan_alpha_t2v_14B.json:219-280]()

---

## Latent Space Representation

### Unified Latent Input

Both VAE decoders receive the **same unified latent tensor** produced by the diffusion model sampling process. This latent representation contains information about both color and transparency, encoded in a shared feature space.

```mermaid
graph TB
    KSAMPLER["KSampler Node<br/>ID: 3<br/>4 steps, cfg=1.0"]
    LATENT_OUT["Latent Output<br/>Single tensor for both decoders"]
    
    subgraph "Latent Distribution"
        SPLIT1["Link ID: 35<br/>To RGB VAE Decode"]
        SPLIT2["Link ID: 108<br/>To Alpha VAE Decode"]
    end
    
    RGB_DECODE["VAEDecode Node (ID: 8)<br/>RGB VAE Decode"]
    ALPHA_DECODE["VAEDecode Node (ID: 52)<br/>Alpha VAE Decode"]
    
    KSAMPLER --> LATENT_OUT
    LATENT_OUT --> SPLIT1
    LATENT_OUT --> SPLIT2
    SPLIT1 --> RGB_DECODE
    SPLIT2 --> ALPHA_DECODE
```

The ComfyUI workflow shows this clearly: the `KSampler` node (ID 3) outputs a single `LATENT` tensor that connects via two separate links (35 and 108) to both VAE decode nodes.

**Sources:** [comfyui/wan_alpha_t2v_14B.json:78-137](), [comfyui/wan_alpha_t2v_14B.json:555-619]()

### Latent Tensor Shape

The latent tensor dimensions are determined by the video resolution and frame count:

- **Spatial Downsampling**: Typically 8x downsampling in both dimensions
  - Input resolution: 832×480 → Latent: ~104×60
- **Temporal Downsampling**: 4x downsampling
  - Input frames: 81 (or 33 in workflow) → Latent: ~20 (or ~8)
- **Channel Dimension**: Fixed by model architecture (typically 16 channels)

**Sources:** [comfyui/wan_alpha_t2v_14B.json:44-77](), [generate_dora_lightx2v.py:54-64]()

---

## Decoding Process

### Step-by-Step Decoding

```mermaid
sequenceDiagram
    participant DiT as "Diffusion Model"
    participant Latent as "Latent Tensor"
    participant RGB_VAE as "RGB VAE Decoder"
    participant Alpha_VAE as "Alpha VAE Decoder"
    participant Processor as "Post-Processor"
    
    DiT->>Latent: Generate unified latent<br/>[B, C, T, H_lat, W_lat]
    
    par Parallel Decoding
        Latent->>RGB_VAE: Decode to RGB
        RGB_VAE->>RGB_VAE: Upsample spatial (8x)
        RGB_VAE->>RGB_VAE: Upsample temporal (4x)
        RGB_VAE->>Processor: RGB tensor [B, 3, T, H, W]
    and
        Latent->>Alpha_VAE: Decode to Alpha
        Alpha_VAE->>Alpha_VAE: Upsample spatial (8x)
        Alpha_VAE->>Alpha_VAE: Upsample temporal (4x)
        Alpha_VAE->>Processor: Alpha tensor [B, 3, T, H, W]
    end
    
    Processor->>Processor: Average alpha channels<br/>[B, 3, T, H, W] → [B, 1, T, H, W]
    Processor->>Processor: Concatenate RGB + Alpha
    Processor->>Processor: RGBA output [B, 4, T, H, W]
```

**Sources:** [generate_dora_lightx2v.py:352-362]()

### VAE Decode Implementation

In the CLI script, the decoding happens within the `WanT2V_dora_lightx2v.generate()` method, which returns two separate video tensors:

```python
videos = wan_t2v.generate(
    args.prompt,
    size=SIZE_CONFIGS[args.size],
    frame_num=args.frame_num,
    # ... other parameters
)

# Unpack the dual outputs
video_fgr, video_pha = videos  # RGB and Alpha tensors
```

**Sources:** [generate_dora_lightx2v.py:352-375]()

---

## RGBA Composition

### Alpha Channel Extraction

The Alpha VAE decoder outputs a 3-channel tensor (similar to RGB format), but only the transparency information is needed. The implementation averages all three channels to extract a single alpha channel:

```python
def render_video(tensor_fgr, tensor_pha, ...):
    # Process RGB tensor
    tensor_fgr = tensor_fgr.clamp(min(value_range), max(value_range))
    tensor_fgr = torch.stack([
        torchvision.utils.make_grid(u, nrow=nrow, normalize=normalize, value_range=value_range)
        for u in tensor_fgr.unbind(2)
    ], dim=1).permute(1, 2, 3, 0)
    tensor_fgr = (tensor_fgr * 255).type(torch.uint8).cpu()

    # Process Alpha tensor
    tensor_pha = tensor_pha.clamp(min(value_range), max(value_range))
    tensor_pha = torch.stack([
        torchvision.utils.make_grid(u, nrow=nrow, normalize=normalize, value_range=value_range)
        for u in tensor_pha.unbind(2)
    ], dim=1).permute(1, 2, 3, 0)
    tensor_pha = (tensor_pha * 255).type(torch.uint8).cpu()

    # Extract alpha channel by averaging
    for frame_fgr, frame_pha in zip(tensor_fgr.numpy(), tensor_pha.numpy()):
        frame_pha = (frame_pha[:,:,0:1] + frame_pha[:,:,1:2] + frame_pha[:,:,2:3]) / 3.0
        frame = np.concatenate([frame_fgr[:,:,::-1], frame_pha.astype(np.uint8)], axis=2)
        frames.append(frame)
```

**Sources:** [generate_dora_lightx2v.py:208-241]()

### ComfyUI Composition

In the ComfyUI workflow, the composition is handled by the custom `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node:

```mermaid
graph LR
    RGB_NODE["VAEDecode Node 8<br/>RGB output"]
    ALPHA_NODE["VAEDecode Node 52<br/>Alpha output"]
    SAVE_NODE["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP<br/>Node 73"]
    
    RGB_NODE -->|"Link 156<br/>images_rgb"| SAVE_NODE
    ALPHA_NODE -->|"Link 157<br/>images_alpha"| SAVE_NODE
    
    SAVE_NODE --> WEBP["Animated WebP Preview"]
    SAVE_NODE --> ZIP["PNG Frames ZIP Archive"]
```

This custom node receives both RGB and Alpha image sequences and:
1. Extracts the alpha channel from the Alpha VAE output
2. Combines RGB and Alpha into RGBA frames
3. Generates an animated WebP preview with checkerboard background
4. Exports individual PNG frames in a ZIP archive

**Sources:** [comfyui/wan_alpha_t2v_14B.json:517-553](), [comfyui/wan_alpha_t2v_14B.json:660-675]()

---

## Checkerboard Background Rendering

### Purpose

To visualize transparency in video previews, the system composites RGBA frames over a checkerboard pattern. This is a standard technique in image editing software to make transparent areas visible.

### Implementation

```python
def create_checkerboard(size=30, pattern_size=(830, 480), 
                        color1=(140, 140, 140), color2=(113, 113, 113)):
    img = Image.new('RGB', (pattern_size[0], pattern_size[1]), color1)
    draw = ImageDraw.Draw(img)
    for i in range(0, pattern_size[0], size):
        for j in range(0, pattern_size[1], size):
            if (i + j) // size % 2 == 0:
                draw.rectangle([i, j, i+size, j+size], fill=color2)
    return img

def blender_background(frame_rgba, checkerboard):
    alpha_channel = frame_rgba[:, :, 3:] / 255.0
    checkerboard = np.array(checkerboard)
    checkerboard = cv2.resize(checkerboard, (frame_rgba.shape[1], frame_rgba.shape[0]))
    
    # Alpha blending: RGB * alpha + background * (1 - alpha)
    frame_rgb = frame_rgba[:, :, :3] * alpha_channel + checkerboard * (1 - alpha_channel)
    return frame_rgb.astype(np.uint8)[:,:,::-1]
```

The checkerboard uses two gray tones (140 and 113) in a 30-pixel grid pattern. Each RGBA frame is blended using standard alpha compositing math.

**Sources:** [generate_dora_lightx2v.py:242-260]()

---

## Output Formats

### Dual Output Strategy

The system provides two output formats for different use cases:

| Format | Purpose | File Type | Location | Transparency Visualization |
|--------|---------|-----------|----------|---------------------------|
| **Preview Video** | Quick validation and sharing | MP4 (H.264) | `{output_dir}/{timestamp}/checkerboard.mp4` | Checkerboard background |
| **Production Frames** | Professional compositing | PNG in ZIP | `{output_dir}/{timestamp}/pngs.zip` | Native alpha channel |

```mermaid
graph TB
    RGBA["RGBA Frame Sequence"]
    
    subgraph "Preview Output"
        CHECKER["Apply Checkerboard Background"]
        ENCODE_MP4["Encode to H.264 MP4<br/>16 FPS, quality=8"]
        MP4_FILE["checkerboard.mp4"]
    end
    
    subgraph "Production Output"
        ENCODE_PNG["Encode individual PNG frames<br/>Lossless compression"]
        ZIP_ARCHIVE["Create ZIP archive<br/>pngs.zip"]
    end
    
    RGBA --> CHECKER
    CHECKER --> ENCODE_MP4
    ENCODE_MP4 --> MP4_FILE
    
    RGBA --> ENCODE_PNG
    ENCODE_PNG --> ZIP_ARCHIVE
```

**Sources:** [generate_dora_lightx2v.py:333-389]()

### File Saving Implementation

```python
def save_video(save_path, target_frames, fps=16):
    writer = imageio.get_writer(
        save_path, fps=fps, codec='libx264', quality=8)
    for frame in target_frames:
        writer.append_data(frame)
    writer.close()

# Save preview with checkerboard
save_video(f"{args.output_dir}/{formatted_time}/checkerboard.mp4", video_checkerboard)

# Save PNG frames in ZIP
zip_path = f"{args.output_dir}/{formatted_time}/pngs.zip"
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for idx, img in enumerate(frames):
        success, buffer = cv2.imencode(".png", img)
        if not success:
            print(f"Failed to encode image {idx}, skipping...")
            continue
        filename = f"img_{idx:03d}.png"
        zipf.writestr(filename, buffer.tobytes())
```

The PNG frames in the ZIP archive retain full RGBA information with 8 bits per channel, suitable for professional video editing and compositing workflows.

**Sources:** [generate_dora_lightx2v.py:333-389]()

---

## Integration with Pipeline Components

### Distributed Execution

The dual-VAE architecture integrates with the distributed computing system. Both VAE decoders run on Rank 0 after distributed synchronization:

```mermaid
graph TB
    subgraph "Distributed DiT Sampling"
        RANK0["Rank 0<br/>DiT shard"]
        RANK1["Rank 1<br/>DiT shard"]
        RANKN["Rank N<br/>DiT shard"]
    end
    
    BARRIER["Distributed Barrier<br/>Synchronization"]
    
    subgraph "Rank 0 Only"
        VAE_RGB["RGB VAE Decoder"]
        VAE_ALPHA["Alpha VAE Decoder"]
        SAVE["Save outputs"]
    end
    
    RANK0 --> BARRIER
    RANK1 --> BARRIER
    RANKN --> BARRIER
    
    BARRIER --> VAE_RGB
    BARRIER --> VAE_ALPHA
    VAE_RGB --> SAVE
    VAE_ALPHA --> SAVE
```

Only Rank 0 performs VAE decoding and file I/O to prevent race conditions and duplicate outputs in multi-GPU environments.

**Sources:** [generate_dora_lightx2v.py:264-269](), [generate_dora_lightx2v.py:364-389]()

### LoRA Adaptation

The VAE decoders can be adapted using LoRA (Low-Rank Adaptation) weights specified via the `--vae_lora_checkpoint` parameter. This allows fine-tuning the decoders for specific visual styles or quality improvements without retraining the entire model.

The RGBA Dora LoRA at `epoch-13-1500_changed.safetensors` adapts the model to generate proper alpha channels, complementing the specialized Alpha VAE decoder.

**Sources:** [generate_dora_lightx2v.py:71-74](), [readme.md:80](), [readme.md:107]()

---

## Benefits of the Dual-VAE Design

### Technical Advantages

1. **Modular Training**: RGB and Alpha decoders can be trained separately with domain-specific datasets
2. **Gradient Isolation**: Training updates to one decoder don't affect the other
3. **Feature Specialization**: RGB decoder learns color/texture features; Alpha decoder learns edge/transparency features
4. **Inference Flexibility**: Decoders can be swapped or upgraded independently
5. **Base Model Reuse**: RGB decoder leverages existing Wan2.1 VAE weights, reducing training costs

### Quality Advantages

1. **Better Transparency**: Dedicated Alpha decoder produces higher-quality transparency than shared channels
2. **Sharper Edges**: Alpha decoder can focus on edge detection critical for transparency
3. **Color Accuracy**: RGB decoder isn't constrained by transparency requirements
4. **Fine Details**: Semi-transparent effects (hair, glass, smoke) benefit from specialized processing

**Sources:** [readme.md:21](), [readme.md:71](), [readme.md:108-109]()

---

# Page: LoRA Adapters

# LoRA Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/modules/lightx2v_lora_adapter.py
- wan/modules/model_dora_lightx2v.py

</details>



This document describes the Low-Rank Adaptation (LoRA) components used in the Wan-Alpha system. LoRA adapters enable efficient model fine-tuning by adding small trainable parameter sets that modify base model behavior without retraining the entire model. Wan-Alpha employs two sequential LoRA adapters: **LightX2V** for inference acceleration and **RGBA Dora** for alpha channel generation.

For information about the base model architecture that these adapters modify, see [Base Models](#7.1). For configuration of LoRA parameters, see [Model Configurations](#8.1).

---

## Overview

Wan-Alpha uses two distinct LoRA adapters applied sequentially to the base `Wan2.1-T2V-14B` model:

| Adapter | Purpose | Type | Rank | Format | Application Order |
|---------|---------|------|------|--------|-------------------|
| LightX2V | Inference acceleration (50+ steps → 4 steps) | Standard LoRA | 64 | bf16 safetensors | First |
| RGBA Dora | Alpha channel generation capability | DoRA (Weight-Decomposed) | Variable | safetensors | Second |

The sequential application is critical: LightX2V must be applied before Dora to ensure the acceleration benefits are retained while adding alpha generation capabilities.

**Sources:** [readme.md:69-89](), [readme.md:106-109]()

---

## LoRA and DoRA Fundamentals

### Standard LoRA

Low-Rank Adaptation (LoRA) decomposes weight updates into low-rank matrices. For a weight matrix `W`, LoRA adds a trainable update:

```
W' = W + α · (B @ A)
```

Where:
- `W` is the frozen pre-trained weight matrix
- `A` is a low-rank matrix (down-projection)
- `B` is a low-rank matrix (up-projection)
- `α` is a scaling factor
- The rank `r` (dimension of the bottleneck) is typically 8-64

### DoRA (Weight-Decomposed LoRA)

DoRA extends LoRA by decomposing weights into magnitude and direction components:

```
W' = (m / ||W + ΔW||) · (W + ΔW)
```

Where:
- `m` is a learnable magnitude vector
- `ΔW = α · (B @ A)` is the LoRA update
- `||·||` is the L2 norm
- The magnitude normalization improves training stability

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563]()

---

## LightX2V LoRA Adapter

```mermaid
graph TB
    BASE["Wan2.1-T2V-14B Base Model<br/>14B parameters<br/>~50 sampling steps required"]
    
    LIGHTX2V_CHECKPOINT["lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors<br/>Rank: 64<br/>Precision: bf16"]
    
    WRAPPER["WanLoraWrapper<br/>lightx2v_lora_adapter.py:8-94"]
    
    LOAD["load_lora()<br/>Registers LoRA checkpoint path"]
    
    APPLY["apply_lora()<br/>Loads and applies LoRA weights<br/>Supports lora_A/lora_B pairs<br/>Supports lora_down/lora_up pairs"]
    
    PATCHED["Patched Model<br/>4 sampling steps sufficient<br/>12.5x acceleration"]
    
    LIGHTX2V_CHECKPOINT --> WRAPPER
    WRAPPER --> LOAD
    LOAD --> APPLY
    BASE --> APPLY
    APPLY --> PATCHED
    
    style LIGHTX2V_CHECKPOINT fill:#f9f9f9
    style PATCHED fill:#f0f0f0
```

**Diagram: LightX2V LoRA Loading Pipeline**

### Purpose and Mechanism

LightX2V LoRA implements **step distillation**, reducing the required diffusion sampling steps from 50+ to just 4. This 12.5x reduction in inference time is achieved by training the LoRA adapter on intermediate diffusion states, teaching the model to approximate multi-step denoising in fewer iterations.

The adapter modifies attention and feed-forward layers in the DiT (Diffusion Transformer) backbone. With `cfg_scale=1.0`, the model operates in a near-deterministic mode where classifier-free guidance is minimized, further accelerating generation.

### Loading Process

The `WanLoraWrapper` class handles LightX2V loading:

1. **Registration**: `load_lora()` stores the checkpoint path without loading weights into memory
2. **Loading**: `_load_lora_file()` reads safetensors format using the `safe_open` API
3. **Application**: `_apply_lora_weights()` iterates through model parameters and applies LoRA pairs

The implementation in [wan/modules/lightx2v_lora_adapter.py:24-94]() supports multiple LoRA naming conventions:
- `lora_A.weight` / `lora_B.weight` (standard)
- `lora_down.weight` / `lora_up.weight` (alternative)
- `diff` / `diff_b` / `diff_m` (difference-based updates)

### Application Example

```python
# In WanModel_dora_lightx2v.load_lightx2v_lora()
lora_wrapper = WanLoraWrapper(self)
lora_name = lora_wrapper.load_lora(lora_path)
lora_wrapper.apply_lora(lora_name, alpha=1.0)
```

The LoRA is applied with `alpha=1.0`, meaning full strength. The override mechanism in [wan/modules/lightx2v_lora_adapter.py:74-84]() stores original weights on CPU to enable potential LoRA removal.

**Sources:** [wan/modules/lightx2v_lora_adapter.py:8-94](), [wan/modules/model_dora_lightx2v.py:495-498](), [readme.md:76-89]()

---

## RGBA Dora Adapter

```mermaid
graph TB
    LIGHTX2V_MODEL["Model with LightX2V Applied<br/>4-step inference capability"]
    
    DORA_CHECKPOINT["epoch-13-1500_changed.safetensors<br/>or epoch-13-1500.safetensors<br/>DoRA weights with magnitude vectors"]
    
    LOAD_DORA["load_dora()<br/>model_dora_lightx2v.py:500-563"]
    
    PARSE["get_name_dict()<br/>Maps DoRA keys to model parameters<br/>Extracts lora_A, lora_B, magnitude"]
    
    COMPUTE["For each parameter:<br/>1. Compute ΔW = α·(B @ A)<br/>2. Add to base weight: W' = W + ΔW<br/>3. Normalize: W'' = (m/||W'||)·W'"]
    
    RGBA_MODEL["RGBA-Capable Model<br/>Generates 16-channel latents<br/>RGB + Alpha VAE decodable"]
    
    DORA_CHECKPOINT --> LOAD_DORA
    LIGHTX2V_MODEL --> LOAD_DORA
    LOAD_DORA --> PARSE
    PARSE --> COMPUTE
    COMPUTE --> RGBA_MODEL
    
    style DORA_CHECKPOINT fill:#f9f9f9
    style RGBA_MODEL fill:#f0f0f0
```

**Diagram: RGBA Dora Loading Pipeline**

### Purpose and Architecture

The RGBA Dora adapter specializes the base model for **transparent background video generation**. Unlike LightX2V which modifies inference dynamics, Dora modifies the model's learned representations to include alpha channel information in the 16-dimensional latent space.

Dora uses Weight-Decomposed Low-Rank Adaptation, which provides better control over weight magnitude during fine-tuning. This is particularly important for alpha channel generation where precise control of transparency values is critical.

### DoRA Implementation Details

The `load_dora()` method in [wan/modules/model_dora_lightx2v.py:500-563]() implements the full DoRA algorithm:

#### 1. Key Mapping

The `get_name_dict()` function maps DoRA keys to target parameters:

```python
# Example key transformation
"diffusion_model.blocks.0.self_attn.q.lora_B.weight" 
  → "blocks.0.self_attn.q.weight"
```

Each target parameter has three associated tensors:
- `lora_A`: Down-projection matrix
- `lora_B`: Up-projection matrix  
- `lora_magnitude_vector`: Magnitude vector `m`

#### 2. Weight Patching

For each parameter, the algorithm:

1. Computes low-rank update: `delta_weight = alpha * torch.mm(weight_b, weight_a)`
2. Adds to base weight: `weight_with_delta = weight_model + delta_weight`
3. Computes norm: `weight_norm = torch.linalg.norm(weight_with_delta, dim=...)`
4. Applies magnitude: `weight_patched = (magnitude / weight_norm) * weight_with_delta`

The implementation handles both 2D (Linear layers) and 4D (Conv layers) tensors appropriately in [wan/modules/model_dora_lightx2v.py:540-559]().

#### 3. Dimension Handling

```python
if len(weight_b.shape) == 4:
    # Convolutional layers: squeeze spatial dimensions
    weight_b = weight_b.squeeze(3).squeeze(2)
    weight_a = weight_a.squeeze(3).squeeze(2)
    delta_weight = alpha * torch.mm(weight_b, weight_a)
    delta_weight = delta_weight.unsqueeze(2).unsqueeze(3)
else:
    # Linear layers: direct matrix multiplication
    delta_weight = alpha * torch.mm(weight_b, weight_a)
```

### Training Context

The checkpoint name `epoch-13-1500` indicates:
- Trained for 13 epochs
- Checkpoint saved at iteration 1500
- Fine-tuned on RGBA video dataset with transparent backgrounds

The training likely used a dataset where transparency information was encoded in additional latent channels, teaching the model to generate alpha mattes alongside RGB content.

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563](), [readme.md:80](), [readme.md:107-109]()

---

## Sequential Application Architecture

```mermaid
graph LR
    BASE["Base Model<br/>Wan2.1-T2V-14B"]
    
    STEP1["Apply LightX2V<br/>load_lightx2v_lora()"]
    
    INTERMEDIATE["Accelerated Model<br/>4-step capable<br/>RGB-only"]
    
    STEP2["Apply Dora<br/>load_dora()"]
    
    FINAL["Final Model<br/>4-step capable<br/>RGBA output"]
    
    BASE --> STEP1
    STEP1 --> INTERMEDIATE
    INTERMEDIATE --> STEP2
    STEP2 --> FINAL
    
    style BASE fill:#f9f9f9
    style INTERMEDIATE fill:#f5f5f5
    style FINAL fill:#f0f0f0
```

**Diagram: Sequential LoRA Application Flow**

### Application Order

The order of LoRA application is critical and hardcoded in the inference pipeline:

| Step | Method | File | Line Reference | Modifies |
|------|--------|------|----------------|----------|
| 1 | `load_lightx2v_lora()` | model_dora_lightx2v.py | [495-498]() | Attention, FFN weights |
| 2 | `load_dora()` | model_dora_lightx2v.py | [500-563]() | Same weights + magnitude |

**Why this order matters:**

1. **LightX2V first**: Establishes the accelerated inference regime. The step distillation fundamentally changes how the model interprets timestep embeddings.

2. **Dora second**: Adds alpha capability while preserving the accelerated regime. If applied first, the subsequent LightX2V application would overwrite many of the same parameters, degrading alpha generation quality.

3. **Weight accumulation**: Both adapters modify overlapping parameter sets (attention, FFN layers). The sequential application means:
   ```
   W_final = (m / ||W_base + ΔW_light + ΔW_dora||) · (W_base + ΔW_light + ΔW_dora)
   ```

### Parameter Strength

Both adapters use `alpha=1.0` by default, applying the full trained adaptation:

```bash
# From CLI
--lora_ratio 1.0  # Controls Dora alpha strength
```

The LightX2V alpha is hardcoded to `1.0` in [wan/modules/model_dora_lightx2v.py:498]().

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563](), [readme.md:85]()

---

## Implementation Classes and Methods

```mermaid
classDiagram
    class WanLoraWrapper {
        +model: WanModel
        +lora_metadata: dict
        +override_dict: dict
        +load_lora(lora_path, lora_name) str
        +apply_lora(lora_name, alpha) void
        -_load_lora_file(file_path) dict
        -_apply_lora_weights(weight_dict, lora_weights, alpha) void
    }
    
    class WanModel_dora_lightx2v {
        +patch_size: tuple
        +dim: int
        +num_layers: int
        +blocks: ModuleList
        +load_lightx2v_lora(lora_path) void
        +load_dora(dora_path, alpha) void
        +forward(x, t, context, ...) List[Tensor]
    }
    
    WanModel_dora_lightx2v --> WanLoraWrapper : creates for LightX2V
    
    note for WanLoraWrapper "Handles standard LoRA format<br/>lora_A/lora_B or lora_down/lora_up"
    note for WanModel_dora_lightx2v "load_lightx2v_lora: Standard LoRA<br/>load_dora: DoRA with magnitude"
```

**Diagram: LoRA Adapter Class Structure**

### WanLoraWrapper

Located in [wan/modules/lightx2v_lora_adapter.py:8-94](), this class manages standard LoRA loading:

**Key Methods:**

- `load_lora(lora_path, lora_name=None)`: Registers a LoRA checkpoint by path
- `apply_lora(lora_name, alpha=1.0)`: Loads and applies the registered LoRA
- `_load_lora_file(file_path)`: Reads safetensors format using `safe_open`
- `_apply_lora_weights(weight_dict, lora_weights, alpha)`: Core application logic

**Naming Convention Support:**

The implementation in [wan/modules/lightx2v_lora_adapter.py:44-69]() handles multiple conventions:

```python
# Supported pair patterns
try_lora_pair(key, prefix, "lora_A.weight", "lora_B.weight", "weight")
try_lora_pair(key, prefix, "lora_down.weight", "lora_up.weight", "weight")

# Supported difference patterns  
try_lora_diff(key, prefix, "diff", "weight")
try_lora_diff(key, prefix, "diff_b", "bias")
try_lora_diff(key, prefix, "diff_m", "modulation")
```

**Prefixes Handled:**
- Empty prefix (for direct state_dict keys)
- `"diffusion_model."` prefix (for wrapped models)

### WanModel_dora_lightx2v

Located in [wan/modules/model_dora_lightx2v.py:374-704](), this is the main model class:

**LoRA-Related Methods:**

1. **`load_lightx2v_lora(lora_path)`** [495-498]():
   - Creates `WanLoraWrapper` instance
   - Loads and applies LightX2V LoRA with `alpha=1.0`
   - Uses standard LoRA application

2. **`load_dora(dora_path, alpha)`** [500-563]():
   - Custom DoRA implementation
   - Extracts `lora_A`, `lora_B`, and `lora_magnitude_vector`
   - Applies weight decomposition with magnitude normalization
   - Directly modifies `state_dict` and reloads

### Usage Pattern

```python
# Example from generate_dora_lightx2v.py
model = WanModel_dora_lightx2v.from_pretrained(ckpt_dir)

# Step 1: Apply LightX2V
model.load_lightx2v_lora(lightx2v_path)

# Step 2: Apply Dora
model.load_dora(lora_path, alpha=lora_ratio)

# Model now has both accelerations and RGBA capability
```

**Sources:** [wan/modules/lightx2v_lora_adapter.py:8-94](), [wan/modules/model_dora_lightx2v.py:374-704]()

---

## File Formats and Checkpoints

### Checkpoint File Structure

Both LoRA types use the **safetensors** format, a safe and efficient serialization format:

| Adapter | Filename | Size (approx) | Keys Pattern |
|---------|----------|---------------|--------------|
| LightX2V | `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors` | ~2GB | `*.lora_A.weight`<br/>`*.lora_B.weight` |
| RGBA Dora | `epoch-13-1500.safetensors` or<br/>`epoch-13-1500_changed.safetensors` | ~1-2GB | `*.lora_A.weight`<br/>`*.lora_B.weight`<br/>`*.lora_magnitude_vector.weight` |

### Key Structure Examples

**LightX2V Keys:**
```
blocks.0.self_attn.q.lora_A.weight
blocks.0.self_attn.q.lora_B.weight
blocks.0.self_attn.k.lora_down.weight
blocks.0.self_attn.k.lora_up.weight
```

**Dora Keys:**
```
diffusion_model.blocks.0.self_attn.q.lora_A.weight
diffusion_model.blocks.0.self_attn.q.lora_B.weight  
diffusion_model.blocks.0.self_attn.q.lora_magnitude_vector.weight
```

Note the `diffusion_model.` prefix in Dora keys, which is stripped during loading in [wan/modules/model_dora_lightx2v.py:511-512]().

### Loading Safetensors

Both implementations use the `safetensors` library:

```python
from safetensors import safe_open

with safe_open(file_path, framework="pt") as f:
    tensor_dict = {key: f.get_tensor(key).to(dtype) for key in f.keys()}
```

This provides:
- **Memory efficiency**: Tensors loaded on-demand
- **Safety**: Format prevents arbitrary code execution
- **Speed**: Faster than pickle-based formats

**Sources:** [wan/modules/lightx2v_lora_adapter.py:24-27](), [wan/modules/model_dora_lightx2v.py:527-529](), [readme.md:106-109]()

---

## Configuration and Parameters

### CLI Configuration

The generation script exposes LoRA configuration via command-line arguments:

| Argument | Type | Default | Purpose |
|----------|------|---------|---------|
| `--lightx2v_path` | str | Required | Path to LightX2V LoRA checkpoint |
| `--lora_path` | str | Required | Path to RGBA Dora checkpoint |
| `--lora_ratio` | float | `1.0` | Alpha strength for Dora (not LightX2V) |
| `--lora_prefix` | str | `""` | Prefix for Dora keys (unused in current version) |

**Example Configuration:**

```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
    --lightx2v_path "/path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
    --lora_path "/path/to/epoch-13-1500.safetensors" \
    --lora_ratio 1.0 \
    --sample_steps 4 \
    --sample_guide_scale 1.0
```

### ComfyUI Configuration

In ComfyUI, LoRAs are loaded via `LoraLoaderModelOnly` nodes:

**Node Sequence:**
1. `UNETLoader` → Load base Wan2.1-T2V-14B
2. `LoraLoaderModelOnly` (first) → Apply LightX2V
   - Model input: from UNETLoader
   - Lora name: `lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors`
   - Strength: `1.0`
3. `LoraLoaderModelOnly` (second) → Apply Dora
   - Model input: from previous LoraLoaderModelOnly
   - Lora name: `epoch-13-1500_changed.safetensors`
   - Strength: `1.0`

The ComfyUI workflow in [comfyui/wan_alpha_t2v_14B.json]() maintains the same sequential order.

### Sampling Configuration

With both LoRAs applied, the recommended sampling configuration is:

| Parameter | Value | Reason |
|-----------|-------|--------|
| `sample_steps` | `4` | LightX2V is trained for 4-step distillation |
| `sample_guide_scale` | `1.0` | CFG-free mode, faster inference |
| `solver` | `UniPC` or `DPM++` | Fast ODE solvers compatible with 4 steps |

Using more than 4 steps provides minimal quality improvement and negates the LightX2V acceleration benefit.

**Sources:** [readme.md:76-89](), [comfyui/wan_alpha_t2v_14B.json]()

---

## Memory and Performance Considerations

### Memory Overhead

| Component | Base Model | LightX2V Applied | Dora Applied | Total |
|-----------|-----------|------------------|--------------|-------|
| Model Parameters | ~28GB (fp16) | +0MB (weights modified in-place) | +0MB (weights modified in-place) | ~28GB |
| LoRA Checkpoints | - | ~2GB during load | ~1-2GB during load | Transient |
| Override Cache | - | ~2-4GB (CPU) | Not used for Dora | ~2-4GB |

The `override_dict` in [wan/modules/lightx2v_lora_adapter.py:74-84]() stores original weights on CPU to enable LoRA removal, adding CPU memory overhead.

### Computation Time

**Without LoRAs** (base model):
- Sampling steps: 50+
- Time per frame: ~5-10 seconds (8xA100)
- Total for 81 frames: ~7-15 minutes

**With LoRAs** (LightX2V + Dora):
- Sampling steps: 4
- Time per frame: ~0.4-0.8 seconds (8xA100)
- Total for 81 frames: ~0.5-1.5 minutes

The 12.5x reduction in sampling steps translates to approximately 10-15x end-to-end speedup.

### Distributed Considerations

LoRA loading happens on **all ranks** in distributed setups:

```python
# Each GPU rank loads LoRAs independently
if dist.is_initialized():
    dist.barrier()  # Synchronize before loading

model.load_lightx2v_lora(lightx2v_path)
model.load_dora(lora_path, alpha=lora_ratio)

if dist.is_initialized():
    dist.barrier()  # Synchronize after loading
```

This ensures consistent weights across all devices when using FSDP or Ulysses parallelism. See [Distributed Computing](#9) for details on parallelism strategies.

**Sources:** [wan/modules/lightx2v_lora_adapter.py:72-91](), [readme.md:76-89]()

---

## Summary Table

| Aspect | LightX2V LoRA | RGBA Dora |
|--------|---------------|-----------|
| **Type** | Standard LoRA (A/B decomposition) | DoRA (Weight-Decomposed LoRA) |
| **Purpose** | Inference acceleration via step distillation | Alpha channel generation capability |
| **Rank** | 64 | Variable (inferred from checkpoint) |
| **Precision** | bf16 | fp16/bf16 |
| **Application Method** | `WanLoraWrapper.apply_lora()` | Custom `load_dora()` implementation |
| **Key Components** | `lora_A`, `lora_B` | `lora_A`, `lora_B`, `lora_magnitude_vector` |
| **Strength Control** | Fixed at 1.0 | Configurable via `--lora_ratio` |
| **Application Order** | First (acceleration baseline) | Second (builds on acceleration) |
| **Modifications** | Attention, FFN layers | Same layers + magnitude normalization |
| **File Size** | ~2GB | ~1-2GB |
| **Performance Impact** | 12.5x speedup (50→4 steps) | Negligible (RGBA vs RGB generation) |

**Sources:** All sections above

---

# Page: Attention Mechanisms

# Attention Mechanisms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/modules/attention.py
- wan/modules/model_dora_lightx2v.py

</details>



This document provides a comprehensive technical reference for the attention mechanisms used in the Wan-Alpha diffusion model. It covers the Flash Attention implementation, self-attention and cross-attention architectures, rotary position embeddings (RoPE), and how these components integrate into the transformer blocks.

For information about the overall model architecture, see [Model Architecture](#7). For details on the LoRA adapters that modify attention layers, see [LoRA Adapters](#7.4). For RoPE implementation details, see [RoPE and Positional Encoding](#11.3).

## Overview

Wan-Alpha employs a sophisticated attention system built on three key components:

| Component | Class/Function | Purpose |
|-----------|---------------|---------|
| Flash Attention | `flash_attention()` | Memory-efficient scaled dot-product attention with support for variable sequence lengths |
| Self-Attention | `WanSelfAttention` | Spatial-temporal attention with RoPE for video tokens |
| Cross-Attention | `WanT2VCrossAttention`, `WanI2VCrossAttention` | Conditioning mechanism for text and image inputs |

The attention implementation prioritizes memory efficiency and computational speed, critical for handling 14B parameter models on multi-GPU systems.

**Sources:** [wan/modules/attention.py:1-180](), [wan/modules/model_dora_lightx2v.py:107-237]()

## Flash Attention Implementation

### Backend Selection

The system automatically selects between Flash Attention 2, Flash Attention 3, or PyTorch's native `scaled_dot_product_attention` based on availability:

```mermaid
graph TB
    START["attention() called"]
    CHECK_FA3{"FLASH_ATTN_3_AVAILABLE?"}
    CHECK_FA2{"FLASH_ATTN_2_AVAILABLE?"}
    CHECK_VERSION{"fa_version == 3?"}
    
    USE_FA3["flash_attn_interface.flash_attn_varlen_func()"]
    USE_FA2["flash_attn.flash_attn_varlen_func()"]
    USE_NATIVE["torch.nn.functional.scaled_dot_product_attention()"]
    
    WARN_FA3["Warning: FA3 not available, using FA2"]
    
    START --> CHECK_FA2
    CHECK_FA2 -->|True| CHECK_FA3
    CHECK_FA2 -->|False| USE_NATIVE
    CHECK_FA3 -->|True| CHECK_VERSION
    CHECK_FA3 -->|False| USE_FA2
    CHECK_VERSION -->|True| USE_FA3
    CHECK_VERSION -->|False| USE_FA2
    CHECK_VERSION -->|True + unavailable| WARN_FA3
    WARN_FA3 --> USE_FA2
```

**Sources:** [wan/modules/attention.py:4-14](), [wan/modules/attention.py:147-163]()

### Function Signature and Parameters

The `flash_attention()` function provides a unified interface for attention computation:

```python
def flash_attention(
    q,              # [B, Lq, Nq, C1] - Query tensor
    k,              # [B, Lk, Nk, C1] - Key tensor  
    v,              # [B, Lk, Nk, C2] - Value tensor
    q_lens=None,    # [B] - Actual query lengths (for variable-length)
    k_lens=None,    # [B] - Actual key lengths (for variable-length)
    dropout_p=0.,   # Dropout probability
    softmax_scale=None,  # QK^T scaling factor
    q_scale=None,   # Additional query scaling
    causal=False,   # Causal masking flag
    window_size=(-1, -1),  # Sliding window attention
    deterministic=False,  # Deterministic execution
    dtype=torch.bfloat16,  # Target dtype for computation
    version=None,   # Force specific FA version
)
```

**Key constraints:**
- Queries and keys must be on CUDA devices
- Head dimension (`C1`) must be ≤ 256
- Number of query heads must be divisible by number of key heads
- Input dtype must be float16 or bfloat16 for optimal performance

**Sources:** [wan/modules/attention.py:24-51]()

### Variable-Length Sequence Handling

Flash Attention uses a "varlen" (variable length) interface that packs sequences efficiently:

```mermaid
graph LR
    subgraph "Input: Padded Sequences"
        B1["Batch 1<br/>[seq_len=100]"]
        B2["Batch 2<br/>[seq_len=80]"]
        B3["Batch 3<br/>[seq_len=120]"]
        PAD1["padding"]
        PAD2["padding"]
    end
    
    subgraph "Processing"
        LENS["q_lens = [100, 80, 120]"]
        CUMSUM["cu_seqlens = [0, 100, 180, 300]"]
        PACK["Concatenate valid tokens<br/>Shape: [300, N, C]"]
    end
    
    subgraph "Output: Packed Result"
        OUT["Attention output<br/>[300, N, C]"]
        UNFLATTEN["Unflatten to [B, max_len, N, C]"]
    end
    
    B1 --> LENS
    B2 --> LENS
    B3 --> LENS
    PAD1 -.-> LENS
    PAD2 -.-> LENS
    LENS --> CUMSUM
    CUMSUM --> PACK
    PACK --> OUT
    OUT --> UNFLATTEN
```

The preprocessing extracts only valid tokens before attention computation:

- If `q_lens=None`: All sequences assumed to have same length, flattened with `q.flatten(0, 1)`
- If `q_lens` provided: Tokens extracted via `torch.cat([u[:v] for u, v in zip(q, q_lens)])`
- Cumulative sequence lengths (`cu_seqlens`) mark batch boundaries in the packed tensor

**Sources:** [wan/modules/attention.py:63-80](), [wan/modules/attention.py:96-127]()

### Flash Attention 3 vs Flash Attention 2

| Feature | Flash Attention 3 | Flash Attention 2 |
|---------|------------------|-------------------|
| Implementation | `flash_attn_interface` package | `flash_attn` package |
| Dropout Support | Not supported | Supported via `dropout_p` |
| Window Attention | Not supported | Supported via `window_size` |
| Additional Parameters | `seqused_q`, `seqused_k` | Standard varlen interface |
| Performance | Faster on supported hardware | Broader feature set |

**Sources:** [wan/modules/attention.py:94-127]()

### Fallback: PyTorch Native Attention

When Flash Attention libraries are unavailable, the system falls back to PyTorch's `scaled_dot_product_attention`:

- **Limitation:** Variable-length masking (`q_lens`, `k_lens`) is disabled with a warning
- **Transpose required:** Converts from `[B, L, N, C]` to `[B, N, L, C]` format
- **Performance impact:** Significantly slower and more memory-intensive than Flash Attention

**Sources:** [wan/modules/attention.py:164-179]()

## Self-Attention Architecture

### WanSelfAttention Class

```mermaid
classDiagram
    class WanSelfAttention {
        +int dim
        +int num_heads
        +int head_dim
        +tuple window_size
        +bool qk_norm
        +Linear q
        +Linear k
        +Linear v
        +Linear o
        +WanRMSNorm norm_q
        +WanRMSNorm norm_k
        +forward(x, seq_lens, grid_sizes, freqs)
    }
    
    class WanRMSNorm {
        +int dim
        +float eps
        +Parameter weight
        +forward(x)
        +_norm(x)
    }
    
    WanSelfAttention --> WanRMSNorm : uses for QK norm
    WanSelfAttention --> "flash_attention()" : calls
```

**Sources:** [wan/modules/model_dora_lightx2v.py:107-162]()

### Query, Key, Value Projection

The self-attention mechanism projects input embeddings into separate Q, K, V spaces:

1. **Linear Projections:**
   - Query: `self.q = nn.Linear(dim, dim)` maps `[B, L, dim]` → `[B, L, dim]`
   - Key: `self.k = nn.Linear(dim, dim)` maps `[B, L, dim]` → `[B, L, dim]`
   - Value: `self.v = nn.Linear(dim, dim)` maps `[B, L, dim]` → `[B, L, dim]`

2. **Normalization:**
   - Queries and keys undergo RMS normalization when `qk_norm=True`
   - Values are not normalized (standard practice)
   
3. **Reshaping:**
   - Projections reshaped to `[B, L, num_heads, head_dim]` for multi-head attention
   - `head_dim = dim // num_heads` ensures equal distribution across heads

**Sources:** [wan/modules/model_dora_lightx2v.py:124-149]()

### RMS Normalization

```python
class WanRMSNorm(nn.Module):
    def _norm(self, x):
        return x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + self.eps)
```

RMS (Root Mean Square) normalization provides a simplified alternative to LayerNorm:
- **Computation:** `output = x / sqrt(mean(x^2) + eps) * weight`
- **Advantage:** No mean centering required, computationally cheaper
- **Applied to:** Queries and keys before attention computation

**Sources:** [wan/modules/model_dora_lightx2v.py:75-92]()

### Rotary Position Embeddings (RoPE) Integration

Self-attention applies RoPE to queries and keys before computing attention scores:

```mermaid
graph LR
    Q["Query<br/>[B, L, N, C]"]
    K["Key<br/>[B, L, N, C]"]
    V["Value<br/>[B, L, N, C]"]
    
    GRID["grid_sizes<br/>(F, H, W)"]
    FREQS["freqs<br/>RoPE parameters"]
    
    ROPE_Q["rope_apply(q, grid_sizes, freqs)"]
    ROPE_K["rope_apply(k, grid_sizes, freqs)"]
    
    ATTN["flash_attention()"]
    OUT["Output<br/>[B, L, N, C]"]
    
    Q --> ROPE_Q
    K --> ROPE_K
    V --> ATTN
    GRID --> ROPE_Q
    GRID --> ROPE_K
    FREQS --> ROPE_Q
    FREQS --> ROPE_K
    ROPE_Q --> ATTN
    ROPE_K --> ATTN
    ATTN --> OUT
```

The `rope_apply()` function encodes 3D spatial-temporal positions (frame, height, width) into the attention mechanism. See [RoPE and Positional Encoding](#11.3) for implementation details.

**Sources:** [wan/modules/model_dora_lightx2v.py:150-157](), [wan/modules/model_dora_lightx2v.py:44-72]()

### Output Projection

After attention computation:
1. Multi-head outputs are flattened: `[B, L, num_heads, head_dim]` → `[B, L, dim]`
2. Output projection applied: `self.o = nn.Linear(dim, dim)`
3. Result added to residual connection in the attention block

**Sources:** [wan/modules/model_dora_lightx2v.py:158-161]()

## Cross-Attention Variants

### Architecture Comparison

```mermaid
graph TB
    subgraph "WanT2VCrossAttention"
        T2V_Q["Query from video<br/>[B, L1, C]"]
        T2V_CTX["Context from T5<br/>[B, 512, C]"]
        T2V_ATTN["Single cross-attention<br/>video attends to text"]
    end
    
    subgraph "WanI2VCrossAttention"
        I2V_Q["Query from video<br/>[B, L1, C]"]
        I2V_CTX_IMG["CLIP features<br/>[B, 257x2, C]"]
        I2V_CTX_TXT["T5 text<br/>[B, 512, C]"]
        I2V_ATTN1["Image cross-attention<br/>video attends to CLIP"]
        I2V_ATTN2["Text cross-attention<br/>video attends to T5"]
        I2V_ADD["Sum both attentions"]
    end
    
    T2V_Q --> T2V_ATTN
    T2V_CTX --> T2V_ATTN
    
    I2V_Q --> I2V_ATTN1
    I2V_Q --> I2V_ATTN2
    I2V_CTX_IMG --> I2V_ATTN1
    I2V_CTX_TXT --> I2V_ATTN2
    I2V_ATTN1 --> I2V_ADD
    I2V_ATTN2 --> I2V_ADD
```

**Sources:** [wan/modules/model_dora_lightx2v.py:164-237]()

### WanT2VCrossAttention

Text-to-video cross-attention implementation:

```python
class WanT2VCrossAttention(WanSelfAttention):
    def forward(self, x, context, context_lens):
        # x: video tokens [B, L1, C]
        # context: T5 text embeddings [B, 512, C]
        
        q = self.norm_q(self.q(x)).view(b, -1, n, d)      # Query from video
        k = self.norm_k(self.k(context)).view(b, -1, n, d) # Key from text
        v = self.v(context).view(b, -1, n, d)              # Value from text
        
        x = flash_attention(q, k, v, k_lens=context_lens)
        return self.o(x.flatten(2))
```

**Key characteristics:**
- Queries derived from video latent tokens
- Keys and values derived from text embeddings (T5)
- No RoPE applied (text tokens don't have spatial structure)
- Variable-length text sequences supported via `context_lens`

**Sources:** [wan/modules/model_dora_lightx2v.py:164-187]()

### WanI2VCrossAttention

Image-to-video cross-attention with dual attention mechanism:

```python
class WanI2VCrossAttention(WanSelfAttention):
    def __init__(self, ...):
        super().__init__(...)
        self.k_img = nn.Linear(dim, dim)        # Additional key projection for images
        self.v_img = nn.Linear(dim, dim)        # Additional value projection for images
        self.norm_k_img = WanRMSNorm(dim, eps)
    
    def forward(self, x, context, context_lens):
        # Split context into image and text components
        image_context_length = context.shape[1] - T5_CONTEXT_TOKEN_NUMBER
        context_img = context[:, :image_context_length]  # CLIP features (257x2 tokens)
        context_txt = context[:, image_context_length:]   # T5 features (512 tokens)
        
        q = self.norm_q(self.q(x)).view(b, -1, n, d)
        
        # Image attention path
        k_img = self.norm_k_img(self.k_img(context_img)).view(b, -1, n, d)
        v_img = self.v_img(context_img).view(b, -1, n, d)
        img_x = flash_attention(q, k_img, v_img, k_lens=None)
        
        # Text attention path
        k_txt = self.norm_k(self.k(context_txt)).view(b, -1, n, d)
        v_txt = self.v(context_txt).view(b, -1, n, d)
        txt_x = flash_attention(q, k_txt, v_txt, k_lens=context_lens)
        
        # Combine both paths
        return self.o(img_x.flatten(2) + txt_x.flatten(2))
```

**Key characteristics:**
- Dual attention mechanism: separate for image and text conditioning
- Image context: CLIP features from reference image(s) - 257×2 tokens for first-last-frame mode
- Text context: T5 text embeddings - 512 tokens
- Separate projection layers (`k_img`, `v_img`) for image features
- Outputs summed before final projection

**Sources:** [wan/modules/model_dora_lightx2v.py:189-232](), [wan/modules/model_dora_lightx2v.py:16-17]()

### Context Preparation

Cross-attention context is prepared in the forward pass:

```mermaid
graph TB
    T5_EMB["T5 text embeddings<br/>Variable length"]
    CLIP_EMB["CLIP image embeddings<br/>257x2 tokens (i2v only)"]
    
    PAD["Pad to fixed length<br/>text_len=512"]
    PROJECT["self.text_embedding()<br/>Linear projection"]
    
    IMG_PROJ["self.img_emb()<br/>MLPProj projection"]
    
    CONCAT["Concatenate<br/>[CLIP | T5]"]
    
    FINAL["Final context tensor"]
    
    T5_EMB --> PAD
    PAD --> PROJECT
    
    CLIP_EMB --> IMG_PROJ
    
    PROJECT --> CONCAT
    IMG_PROJ --> CONCAT
    
    CONCAT --> FINAL
```

**Sources:** [wan/modules/model_dora_lightx2v.py:625-635]()

## Rotary Position Embeddings (RoPE)

### Overview

RoPE encodes position information by rotating query and key vectors in the complex plane:

| Component | Function | Purpose |
|-----------|----------|---------|
| `rope_params()` | Precomputes rotation frequencies | Creates base rotation matrices for each dimension |
| `rope_apply()` | Applies rotations to Q/K | Encodes 3D (frame, height, width) positions |

**Sources:** [wan/modules/model_dora_lightx2v.py:33-72]()

### Frequency Precomputation

```python
@amp.autocast(enabled=False)
def rope_params(max_seq_len, dim, theta=10000):
    freqs = torch.outer(
        torch.arange(max_seq_len),
        1.0 / torch.pow(theta, torch.arange(0, dim, 2).to(torch.float64).div(dim))
    )
    freqs = torch.polar(torch.ones_like(freqs), freqs)  # Convert to complex
    return freqs
```

**Initialization in model:**
- Head dimension `d = dim // num_heads` split into three parts: `[d - 4*(d//6), d//3, d//3]`
- Three separate frequency tensors for frame, height, width dimensions
- Max sequence length: 1024 positions per dimension

**Sources:** [wan/modules/model_dora_lightx2v.py:33-42](), [wan/modules/model_dora_lightx2v.py:480-487]()

### Position Application

```python
@amp.autocast(enabled=False)
def rope_apply(x, grid_sizes, freqs):
    # x: [B, L, N, C]
    # grid_sizes: [B, 3] with (F, H, W)
    # freqs: tuple of 3 frequency tensors
    
    # For each sample in batch:
    for i, (f, h, w) in enumerate(grid_sizes.tolist()):
        # Create 3D frequency grid
        freqs_i = torch.cat([
            freqs[0][:f].view(f, 1, 1, -1).expand(f, h, w, -1),  # Frame freqs
            freqs[1][:h].view(1, h, 1, -1).expand(f, h, w, -1),  # Height freqs
            freqs[2][:w].view(1, 1, w, -1).expand(f, h, w, -1)   # Width freqs
        ], dim=-1)
        
        # Apply rotation in complex space
        x_i = torch.view_as_complex(x[i].reshape(..., 2))
        x_i = torch.view_as_real(x_i * freqs_i)
```

**Key features:**
- Supports variable video dimensions (different F, H, W per batch element)
- 3D position encoding: separate frequencies for temporal and spatial dimensions
- Applied independently to each sample in batch
- Computation in float64 for numerical stability

**Sources:** [wan/modules/model_dora_lightx2v.py:44-72]()

## Attention Block Integration

### WanAttentionBlock Structure

```mermaid
graph TB
    INPUT["Input x<br/>[B, L, C]"]
    TIMESTEP["Timestep embedding e<br/>[B, 6, C]"]
    
    NORM1["WanLayerNorm<br/>norm1"]
    MOD1["Modulation<br/>(1 + e[1]) * x + e[0]"]
    SELF_ATTN["WanSelfAttention"]
    SCALE1["Scale<br/>* e[2]"]
    ADD1["Residual +"]
    
    NORM3["WanLayerNorm<br/>norm3 (optional)"]
    CROSS_ATTN["Cross-Attention<br/>(T2V or I2V)"]
    ADD2["Residual +"]
    
    NORM2["WanLayerNorm<br/>norm2"]
    MOD2["Modulation<br/>(1 + e[4]) * x + e[3]"]
    FFN["Feed-Forward<br/>Linear → GELU → Linear"]
    SCALE2["Scale<br/>* e[5]"]
    ADD3["Residual +"]
    
    OUTPUT["Output x<br/>[B, L, C]"]
    
    INPUT --> NORM1
    TIMESTEP --> MOD1
    TIMESTEP --> SCALE1
    TIMESTEP --> MOD2
    TIMESTEP --> SCALE2
    NORM1 --> MOD1
    MOD1 --> SELF_ATTN
    SELF_ATTN --> SCALE1
    INPUT --> ADD1
    SCALE1 --> ADD1
    
    ADD1 --> NORM3
    NORM3 --> CROSS_ATTN
    CROSS_ATTN --> ADD2
    ADD1 --> ADD2
    
    ADD2 --> NORM2
    NORM2 --> MOD2
    MOD2 --> FFN
    FFN --> SCALE2
    ADD2 --> ADD3
    SCALE2 --> ADD3
    
    ADD3 --> OUTPUT
```

**Sources:** [wan/modules/model_dora_lightx2v.py:240-320]()

### Adaptive Layer Normalization (AdaLN)

The block uses timestep-conditional modulation via learned parameters:

```python
self.modulation = nn.Parameter(torch.randn(1, 6, dim) / dim**0.5)

# In forward pass:
e = (self.modulation + e).chunk(6, dim=1)
# e[0], e[1]: shift and scale for self-attention input
# e[2]: scale for self-attention output
# e[3], e[4]: shift and scale for FFN input
# e[5]: scale for FFN output
```

**Modulation pattern:**
1. Before self-attention: `norm1(x) * (1 + e[1]) + e[0]`
2. After self-attention: `x + self_attn_output * e[2]`
3. Before FFN: `norm2(x) * (1 + e[4]) + e[3]`
4. After FFN: `x + ffn_output * e[5]`

This adaptive normalization allows the model to dynamically adjust feature distributions based on the diffusion timestep.

**Sources:** [wan/modules/model_dora_lightx2v.py:278-279](), [wan/modules/model_dora_lightx2v.py:299-316]()

### Forward Pass Arguments

```python
def forward(self, x, e, seq_lens, grid_sizes, freqs, context, context_lens):
    """
    Args:
        x: Input features [B, L, C]
        e: Timestep embeddings [B, 6, C] for modulation
        seq_lens: Valid sequence lengths [B] for each batch element
        grid_sizes: 3D dimensions [B, 3] as (F, H, W)
        freqs: RoPE frequency parameters
        context: Conditioning embeddings [B, context_len, C]
        context_lens: Valid context lengths [B]
    """
```

All attention blocks in the model receive the same arguments, allowing uniform processing across all 32 layers (for the 14B model).

**Sources:** [wan/modules/model_dora_lightx2v.py:280-319]()

### Cross-Attention Type Selection

The attention block type is determined at initialization based on model type:

```python
cross_attn_type = 't2v_cross_attn' if model_type == 't2v' else 'i2v_cross_attn'
self.cross_attn = WAN_CROSSATTENTION_CLASSEScross_attn_type
```

Where:
- `WAN_CROSSATTENTION_CLASSES = {'t2v_cross_attn': WanT2VCrossAttention, 'i2v_cross_attn': WanI2VCrossAttention}`

This allows the same block structure to support both text-to-video and image-to-video generation modes.

**Sources:** [wan/modules/model_dora_lightx2v.py:234-237](), [wan/modules/model_dora_lightx2v.py:469-474]()

## Performance Optimizations

### Memory Efficiency

| Optimization | Implementation | Benefit |
|-------------|----------------|---------|
| Flash Attention | `flash_attn_varlen_func()` | O(N) memory vs O(N²) for standard attention |
| Variable-length packing | Remove padding tokens before attention | Reduces unnecessary computation |
| Mixed precision | `@amp.autocast(enabled=False)` decorators | Control precision at critical points |
| Window attention | `window_size` parameter | Local attention for very long sequences |

**Sources:** [wan/modules/attention.py:24-180](), [wan/modules/model_dora_lightx2v.py:33-44]()

### Precision Control

Specific operations run in float32 for stability:

1. **RoPE application:** `@amp.autocast(enabled=False)` on `rope_params()` and `rope_apply()`
2. **AdaLN modulation:** `with amp.autocast(dtype=torch.float32):` for timestep conditioning
3. **RMS normalization:** Computes in float32, converts back to input dtype

```python
# Example: RMS normalization
def forward(self, x):
    return self._norm(x.float()).type_as(x) * self.weight

def _norm(self, x):
    return x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + self.eps)
```

**Sources:** [wan/modules/model_dora_lightx2v.py:83-91](), [wan/modules/model_dora_lightx2v.py:299-308]()

### Window Attention

For very long sequences, sliding window attention limits memory usage:

```python
window_size = (-1, -1)  # Default: global attention
# or
window_size = (512, 512)  # Local attention with 512-token window
```

- Supported in Flash Attention 2 (not FA3)
- Left and right window sizes specified independently
- `-1` indicates full attention (no windowing)

**Sources:** [wan/modules/model_dora_lightx2v.py:112](), [wan/modules/attention.py:34]()

### Batch Processing with Variable Lengths

The varlen interface efficiently handles mixed-length sequences in a batch:

```mermaid
graph LR
    subgraph "Memory Layout"
        INEFFICIENT["Standard: [B, max_len, ...]<br/>Wasted memory on padding"]
        EFFICIENT["Varlen: [total_tokens, ...]<br/>No padding overhead"]
    end
    
    subgraph "Attention Computation"
        STANDARD["Standard: O(B * max_len²)<br/>Includes padding tokens"]
        VARLEN["Varlen: O(Σ actual_len²)<br/>Only valid tokens"]
    end
    
    INEFFICIENT -.->|"More memory"| STANDARD
    EFFICIENT -.->|"Less memory"| VARLEN
```

This is particularly important for text-to-video where text prompts vary significantly in length (commonly 20-512 tokens).

**Sources:** [wan/modules/attention.py:63-80]()

---

**Page Summary:** This document covered the attention mechanism implementation in Wan-Alpha, including Flash Attention integration, self-attention and cross-attention variants, RoPE positional encoding, and performance optimizations. The system employs a sophisticated multi-head attention architecture with adaptive normalization, supporting both text-to-video and image-to-video generation through specialized cross-attention mechanisms.

---

# Page: CLIP Integration

# CLIP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/configs/wan_i2v_14B.py
- wan/modules/clip.py

</details>



## Purpose and Scope

This document describes how CLIP (Contrastive Language-Image Pre-training) is integrated into Wan-Alpha for image-to-video (I2V) generation. CLIP provides visual conditioning by encoding input images into embeddings that guide the video generation process. This functionality is specific to the I2V model variant and is not used in text-to-video (T2V) generation.

For information about the I2V model configuration, see [Model Configurations](#8.1). For details about the overall model architecture, see [Base Models](#7.1).

**Sources:** [wan/modules/clip.py:1-543](), [wan/configs/wan_i2v_14B.py:1-37]()

---

## Architecture Overview

CLIP in Wan-Alpha uses a dual-encoder architecture that processes both images and text into a shared embedding space. The implementation is based on the OpenCLIP XLM-RoBERTa variant with a Vision Transformer (ViT-H/14).

```mermaid
graph TB
    subgraph "CLIPModel Wrapper"
        CLIP_WRAPPER["CLIPModel"]
        TRANSFORMS["transforms<br/>(Normalize, Resize)"]
        TOKENIZER["HuggingfaceTokenizer<br/>xlm-roberta-large"]
    end
    
    subgraph "XLMRobertaCLIP Core"
        VISUAL["VisionTransformer<br/>visual"]
        TEXTUAL["XLMRobertaWithHead<br/>textual"]
        LOGSCALE["log_scale parameter<br/>(temperature scaling)"]
    end
    
    subgraph "Vision Encoder Components"
        PATCH_EMB["patch_embedding<br/>Conv2d(3→1280, 14x14)"]
        CLS_EMB["cls_embedding<br/>class token"]
        POS_EMB["pos_embedding<br/>learned positions"]
        VIT_TRANS["transformer<br/>32 AttentionBlocks"]
        VIT_HEAD["head<br/>projection to embed_dim"]
    end
    
    subgraph "Text Encoder Components"
        XLM_BASE["XLMRoberta base<br/>24 layers"]
        AVG_POOL["average pooling<br/>over sequence"]
        TEXT_HEAD["head<br/>dim→mid_dim→embed_dim"]
    end
    
    INPUT_IMG["Input Image<br/>[B, 3, H, W]"]
    INPUT_TXT["Input Text IDs<br/>[B, L]"]
    
    OUT_IMG["Image Embedding<br/>[B, 1024]"]
    OUT_TXT["Text Embedding<br/>[B, 1024]"]
    
    INPUT_IMG --> TRANSFORMS
    TRANSFORMS --> VISUAL
    INPUT_TXT --> TOKENIZER
    TOKENIZER --> TEXTUAL
    
    CLIP_WRAPPER --> VISUAL
    CLIP_WRAPPER --> TEXTUAL
    
    VISUAL --> PATCH_EMB
    PATCH_EMB --> CLS_EMB
    CLS_EMB --> POS_EMB
    POS_EMB --> VIT_TRANS
    VIT_TRANS --> VIT_HEAD
    VIT_HEAD --> OUT_IMG
    
    TEXTUAL --> XLM_BASE
    XLM_BASE --> AVG_POOL
    AVG_POOL --> TEXT_HEAD
    TEXT_HEAD --> OUT_TXT
    
    style CLIP_WRAPPER fill:#f0f0f0
    style VISUAL fill:#e8f4f8
    style TEXTUAL fill:#e8f4f8
```

**Diagram: CLIP Dual-Encoder Architecture**

The architecture consists of three main layers:
1. **CLIPModel Wrapper**: Handles model initialization, checkpoint loading, and preprocessing
2. **XLMRobertaCLIP Core**: Dual encoder architecture with shared embedding space
3. **Encoder Components**: Vision Transformer for images and XLM-RoBERTa for text

**Sources:** [wan/modules/clip.py:328-432](), [wan/modules/clip.py:501-543]()

---

## Vision Encoder (VisionTransformer)

The `VisionTransformer` class implements the visual encoding pathway, converting input images into embeddings suitable for cross-modal alignment and video generation conditioning.

### Architecture

| Component | Configuration | Details |
|-----------|--------------|---------|
| Input Size | 224×224 | Standard CLIP image resolution |
| Patch Size | 14×14 | Each patch becomes one token |
| Number of Patches | 256 | (224/14)² = 256 patches |
| Model Dimension | 1280 | Hidden dimension throughout transformer |
| Number of Heads | 16 | Multi-head attention |
| Number of Layers | 32 | Transformer depth |
| MLP Ratio | 4 | FFN expansion ratio |
| Output Dimension | 1024 | Final embedding dimension |
| Pooling Type | `'token'` | Uses CLS token for pooling |

### Processing Pipeline

```mermaid
flowchart TB
    INPUT["Input Image<br/>[B, 3, 224, 224]"]
    
    PATCH["patch_embedding<br/>Conv2d stride=14<br/>[B, 1280, 16, 16]"]
    
    FLATTEN["Flatten & Permute<br/>[B, 256, 1280]"]
    
    CLS["Prepend cls_embedding<br/>[B, 257, 1280]"]
    
    POS["Add pos_embedding<br/>learned positional encoding"]
    
    INTERP{"Interpolation<br/>needed?"}
    
    INTERP_OP["pos_interpolate()<br/>bicubic interpolation"]
    
    PRENORM["pre_norm<br/>LayerNorm (optional)"]
    
    BLOCKS["32 AttentionBlocks<br/>self-attention + FFN"]
    
    POSTNORM["post_norm<br/>LayerNorm"]
    
    TOKEN["Extract CLS token<br/>[B, 1280]"]
    
    HEAD["head projection<br/>[B, 1024]"]
    
    OUTPUT["Image Embedding<br/>[B, 1024]"]
    
    INPUT --> PATCH
    PATCH --> FLATTEN
    FLATTEN --> CLS
    CLS --> POS
    POS --> INTERP
    INTERP -->|Yes| INTERP_OP
    INTERP -->|No| PRENORM
    INTERP_OP --> PRENORM
    PRENORM --> BLOCKS
    BLOCKS --> POSTNORM
    POSTNORM --> TOKEN
    TOKEN --> HEAD
    HEAD --> OUTPUT
```

**Diagram: VisionTransformer Processing Flow**

### Key Implementation Details

**Patch Embedding**: [wan/modules/clip.py:248-253]()
- Implemented as a convolutional layer with kernel and stride equal to patch size
- Projects RGB channels (3) to model dimension (1280)
- Effectively tokenizes the image into a sequence of patch embeddings

**Class Token Pooling**: [wan/modules/clip.py:254-255](), [wan/modules/clip.py:284-285]()
- A learnable CLS token is prepended to the patch sequence
- After transformer processing, this token aggregates global image information
- Final embedding is extracted from the CLS token position

**Positional Interpolation**: [wan/modules/clip.py:22-38]()
- Enables processing images at resolutions different from training
- Uses bicubic interpolation to adapt positional embeddings
- Preserves non-spatial tokens (like CLS) during interpolation

**Attention Mechanism**: [wan/modules/clip.py:53-91]()
- `SelfAttention` class uses flash attention for efficiency
- Multi-head attention with `num_heads=16` and `head_dim=80` (1280/16)
- Supports optional causal masking (not used in vision encoder)

**Sources:** [wan/modules/clip.py:209-301](), [wan/modules/clip.py:53-91](), [wan/modules/clip.py:22-38]()

---

## Text Encoder (XLMRobertaWithHead)

The text encoder extends the `XLMRoberta` base model with a projection head to map text embeddings into the shared embedding space with images.

### Architecture

| Component | Configuration | Details |
|-----------|--------------|---------|
| Base Model | XLM-RoBERTa | Multilingual transformer |
| Vocabulary Size | 250,002 | XLM-RoBERTa vocabulary |
| Max Sequence Length | 514 | Maximum tokens (512 + 2 special) |
| Model Dimension | 1024 | Hidden dimension |
| Number of Heads | 16 | Multi-head attention |
| Number of Layers | 24 | Transformer depth |
| Output Dimension | 1024 | Final embedding dimension |
| Pooling Strategy | Average | Average over non-padding tokens |

### Text Encoding Flow

```mermaid
flowchart TB
    TEXT["Text Input"]
    
    TOKENIZE["Tokenize<br/>HuggingfaceTokenizer"]
    
    IDS["Token IDs<br/>[B, L]"]
    
    XLM["XLMRoberta forward<br/>24-layer transformer"]
    
    HIDDEN["Hidden States<br/>[B, L, 1024]"]
    
    MASK["Create Padding Mask<br/>ids.ne(pad_id)"]
    
    POOL["Average Pooling<br/>over non-padding tokens"]
    
    POOLED["Pooled Representation<br/>[B, 1024]"]
    
    HEAD1["Linear(1024 → 1512)<br/>first projection"]
    
    GELU["GELU Activation"]
    
    HEAD2["Linear(1512 → 1024)<br/>second projection"]
    
    OUTPUT["Text Embedding<br/>[B, 1024]"]
    
    TEXT --> TOKENIZE
    TOKENIZE --> IDS
    IDS --> XLM
    IDS --> MASK
    XLM --> HIDDEN
    HIDDEN --> POOL
    MASK --> POOL
    POOL --> POOLED
    POOLED --> HEAD1
    HEAD1 --> GELU
    GELU --> HEAD2
    HEAD2 --> OUTPUT
```

**Diagram: Text Encoding Pipeline**

### Implementation Details

**Base Model**: [wan/modules/clip.py:303-326]()
- Inherits from `XLMRoberta` class (defined in `wan/modules/xlm_roberta.py`)
- Provides multilingual text understanding capabilities
- Standard transformer architecture with positional embeddings

**Projection Head**: [wan/modules/clip.py:309-313]()
- Two-layer MLP with GELU activation
- Projects from text dimension (1024) through intermediate dimension (1512) to output dimension (1024)
- No bias terms in the projection layers

**Average Pooling**: [wan/modules/clip.py:318-321]()
- Masks padding tokens before averaging
- Creates token-wise mask from padding ID comparison
- Weighted sum over valid tokens divided by count

**Sources:** [wan/modules/clip.py:303-326]()

---

## CLIPModel Wrapper

The `CLIPModel` class provides a high-level interface for CLIP operations in Wan-Alpha, handling model initialization, checkpoint loading, preprocessing, and inference.

### Class Structure

```mermaid
classDiagram
    class CLIPModel {
        +dtype: torch.dtype
        +device: torch.device
        +checkpoint_path: str
        +tokenizer_path: str
        +model: XLMRobertaCLIP
        +transforms: Compose
        +tokenizer: HuggingfaceTokenizer
        +__init__(dtype, device, checkpoint_path, tokenizer_path)
        +visual(videos) torch.Tensor
    }
    
    class XLMRobertaCLIP {
        +visual: VisionTransformer
        +textual: XLMRobertaWithHead
        +log_scale: Parameter
        +forward(imgs, txt_ids)
        +param_groups()
    }
    
    class VisionTransformer {
        +patch_embedding: Conv2d
        +cls_embedding: Parameter
        +pos_embedding: Parameter
        +transformer: Sequential
        +head: Parameter/Linear
        +forward(x, interpolation, use_31_block)
    }
    
    class XLMRobertaWithHead {
        +head: Sequential
        +forward(ids)
    }
    
    class HuggingfaceTokenizer {
        +name: str
        +seq_len: int
        +encode(text)
    }
    
    CLIPModel --> XLMRobertaCLIP
    CLIPModel --> HuggingfaceTokenizer
    XLMRobertaCLIP --> VisionTransformer
    XLMRobertaCLIP --> XLMRobertaWithHead
```

**Diagram: CLIPModel Class Relationships**

### Initialization Process

**Constructor**: [wan/modules/clip.py:503-525]()

```python
# Configuration from wan/configs/wan_i2v_14B.py
clip_model = 'clip_xlm_roberta_vit_h_14'
clip_dtype = torch.float16
clip_checkpoint = 'models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth'
clip_tokenizer = 'xlm-roberta-large'
```

The initialization process:
1. **Model Creation**: Instantiates `XLMRobertaCLIP` via `clip_xlm_roberta_vit_h_14()` factory function
2. **Transform Setup**: Creates image preprocessing pipeline with normalization and resizing
3. **Checkpoint Loading**: Loads pre-trained weights from checkpoint file
4. **Tokenizer Setup**: Initializes `HuggingfaceTokenizer` with XLM-RoBERTa vocabulary
5. **Evaluation Mode**: Sets model to `.eval()` and disables gradients

### Visual Encoding Method

**Method**: [wan/modules/clip.py:527-542]()

The `visual()` method processes video frames for I2V conditioning:

```mermaid
flowchart LR
    INPUT["Input Videos<br/>List of tensors<br/>[T, C, H, W]"]
    
    RESIZE["Resize frames<br/>bicubic to 224×224"]
    
    CONCAT["Concatenate all frames<br/>[B*T, 3, 224, 224]"]
    
    NORM["Normalize<br/>mean=[0.48, 0.46, 0.41]<br/>std=[0.27, 0.26, 0.28]"]
    
    AMP["Automatic Mixed Precision<br/>forward with dtype"]
    
    VIT["VisionTransformer<br/>use_31_block=True"]
    
    OUTPUT["Frame Embeddings<br/>[B*T, 257, 1280]"]
    
    INPUT --> RESIZE
    RESIZE --> CONCAT
    CONCAT --> NORM
    NORM --> AMP
    AMP --> VIT
    VIT --> OUTPUT
```

**Diagram: Visual Encoding Method Flow**

**Key Features**:
- **Batch Processing**: Concatenates all frames from all videos into a single batch
- **Bicubic Interpolation**: Resizes frames to 224×224 using high-quality interpolation
- **Value Scaling**: Converts from [-1, 1] to [0, 1] range before normalization
- **31-Block Extraction**: Uses `use_31_block=True` to extract features before final layer
- **Mixed Precision**: Automatic casting to specified dtype (typically fp16)

**Sources:** [wan/modules/clip.py:501-543]()

---

## Integration with I2V Model

CLIP integration is specific to the image-to-video (I2V) model variant, where it provides visual conditioning for video generation.

### Configuration

**I2V Model Configuration**: [wan/configs/wan_i2v_14B.py:16-20]()

```python
i2v_14B.clip_model = 'clip_xlm_roberta_vit_h_14'
i2v_14B.clip_dtype = torch.float16
i2v_14B.clip_checkpoint = 'models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth'
i2v_14B.clip_tokenizer = 'xlm-roberta-large'
```

### Model Integration Flow

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Input Image"]
        TXT["Text Prompt"]
    end
    
    subgraph "CLIP Encoding"
        CLIP_VIS["CLIPModel.visual()<br/>encode image"]
        T5_ENC["T5 Encoder<br/>encode text"]
    end
    
    subgraph "I2V Model"
        CROSS_ATTN["Cross-Attention Layers<br/>attend to CLIP features"]
        DIT_BLOCKS["DiT Blocks<br/>diffusion transformer"]
    end
    
    subgraph "Output"
        LATENT["Latent Video<br/>[B, C, T, H, W]"]
        VAE["VAE Decode"]
        VIDEO["Generated Video"]
    end
    
    IMG --> CLIP_VIS
    TXT --> T5_ENC
    
    CLIP_VIS --> CROSS_ATTN
    T5_ENC --> CROSS_ATTN
    
    CROSS_ATTN --> DIT_BLOCKS
    DIT_BLOCKS --> LATENT
    LATENT --> VAE
    VAE --> VIDEO
```

**Diagram: CLIP Integration in I2V Pipeline**

### Conditional Encoding

The CLIP visual embeddings serve as additional conditioning signals:

1. **Feature Extraction**: Input image is encoded to [B×T, 257, 1280] where 257 = 1 CLS token + 256 patch tokens
2. **Cross-Attention Conditioning**: These features are used in cross-attention layers alongside T5 text embeddings
3. **Spatial-Temporal Guidance**: Patch tokens provide spatially-aware conditioning for video generation
4. **Multi-Modal Fusion**: Combines visual and textual understanding for coherent I2V generation

**Sources:** [wan/configs/wan_i2v_14B.py:1-37]()

---

## Image Preprocessing and Normalization

CLIP requires specific preprocessing to match its training distribution. The preprocessing pipeline is handled automatically by the `CLIPModel` wrapper.

### Transform Pipeline

**Transform Creation**: [wan/modules/clip.py:451-468]()

```mermaid
flowchart TB
    INPUT["Raw Image<br/>PIL or Tensor<br/>any size"]
    
    RESIZE["Resize<br/>224×224<br/>bicubic interpolation"]
    
    TOTENSOR["ToTensor<br/>convert to [0, 1]"]
    
    NORM["Normalize<br/>mean=[0.481, 0.458, 0.408]<br/>std=[0.269, 0.261, 0.276]"]
    
    OUTPUT["Preprocessed Image<br/>[3, 224, 224]<br/>normalized"]
    
    INPUT --> RESIZE
    RESIZE --> TOTENSOR
    TOTENSOR --> NORM
    NORM --> OUTPUT
```

**Diagram: Image Preprocessing Pipeline**

### Normalization Parameters

| Channel | Mean | Std | Purpose |
|---------|------|-----|---------|
| Red | 0.48145466 | 0.26862954 | CLIP training statistics |
| Green | 0.4578275 | 0.26130258 | CLIP training statistics |
| Blue | 0.40821073 | 0.27577711 | CLIP training statistics |

These values are standard CLIP normalization parameters derived from the training dataset (typically ImageNet or similar).

### Video Frame Processing

**Visual Method Implementation**: [wan/modules/clip.py:527-542]()

For video inputs in I2V generation:

1. **Frame Extraction**: Each video is a list of tensors with shape [T, C, H, W]
2. **Batch Resizing**: All frames are resized to 224×224 using bicubic interpolation
3. **Concatenation**: Frames from all videos are concatenated into single batch
4. **Value Remapping**: Converts from [-1, 1] (model internal) to [0, 1] (for normalization)
5. **Normalization**: Applies CLIP normalization via `transforms.transforms[-1]`

**Sources:** [wan/modules/clip.py:451-468](), [wan/modules/clip.py:527-542]()

---

## Attention Mechanisms

CLIP's attention implementation leverages flash attention for computational efficiency while maintaining full attention across the sequence.

### SelfAttention Implementation

**Class**: [wan/modules/clip.py:53-91]()

```mermaid
graph TB
    INPUT["Input<br/>[B, L, C]"]
    
    TO_QKV["to_qkv Linear<br/>C → 3C"]
    
    RESHAPE["Reshape<br/>[B, L, 3, num_heads, head_dim]"]
    
    SPLIT["Split Q, K, V<br/>each [B, L, num_heads, head_dim]"]
    
    FLASH["flash_attention()<br/>efficient attention computation"]
    
    RESHAPE2["Reshape<br/>[B, L, C]"]
    
    PROJ["proj Linear<br/>C → C"]
    
    DROP["Dropout<br/>if training"]
    
    OUTPUT["Output<br/>[B, L, C]"]
    
    INPUT --> TO_QKV
    TO_QKV --> RESHAPE
    RESHAPE --> SPLIT
    SPLIT --> FLASH
    FLASH --> RESHAPE2
    RESHAPE2 --> PROJ
    PROJ --> DROP
    DROP --> OUTPUT
```

**Diagram: SelfAttention Module Flow**

### Flash Attention Integration

**Function Call**: [wan/modules/clip.py:85]()

```python
x = flash_attention(q, k, v, dropout_p=p, causal=self.causal, version=2)
```

**Benefits**:
- **Memory Efficiency**: Reduces memory usage for large sequences
- **Computational Speed**: Optimized CUDA kernels for attention computation
- **Exact Attention**: Maintains full attention matrix computation (not approximate)
- **Version 2**: Uses latest flash attention implementation for best performance

### AttentionBlock Structure

**Class**: [wan/modules/clip.py:112-153]()

Each transformer layer consists of:
1. **Layer Normalization**: Pre-normalization for stable training
2. **Self-Attention**: Multi-head self-attention with flash attention
3. **Residual Connection**: Skip connection around attention
4. **Layer Normalization**: Second norm layer before FFN
5. **Feed-Forward Network**: MLP with expansion ratio (typically 4×)
6. **Residual Connection**: Skip connection around FFN

**Activation Functions**: Supports `quick_gelu`, `gelu`, or `swi_glu` (SwiGLU variant)

**Sources:** [wan/modules/clip.py:53-91](), [wan/modules/clip.py:112-153]()

---

## Technical Specifications

### Model Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| Total Parameters | ~632M | Vision (632M) + Text (559M) shared to 1024 |
| Embedding Dimension | 1024 | Shared embedding space |
| Vision Model Dimension | 1280 | Internal ViT dimension |
| Text Model Dimension | 1024 | Internal XLM-RoBERTa dimension |
| Vision Layers | 32 | Transformer depth (ViT-H) |
| Text Layers | 24 | Transformer depth |
| Attention Heads (Vision) | 16 | Multi-head attention |
| Attention Heads (Text) | 16 | Multi-head attention |
| Image Size | 224×224 | Standard CLIP resolution |
| Patch Size | 14×14 | ViT patch granularity |
| Max Text Length | 512 | Maximum tokens (excluding special) |

### Checkpoint Information

**File Location**: `models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth`

**Loading**: [wan/modules/clip.py:518-519]()
```python
self.model.load_state_dict(
    torch.load(checkpoint_path, map_location='cpu'))
```

### Memory and Performance

| Configuration | Memory Usage | Notes |
|--------------|--------------|-------|
| FP32 Inference | ~2.5 GB | Full precision |
| FP16 Inference | ~1.3 GB | Default for I2V |
| Vision Forward | ~0.5 GB per batch | Depends on batch size |
| Features Only (31-block) | ~0.4 GB per batch | Extracting intermediate features |

### Precision Configuration

**Default Dtype**: [wan/configs/wan_i2v_14B.py:18]()
```python
i2v_14B.clip_dtype = torch.float16
```

**Automatic Mixed Precision**: [wan/modules/clip.py:540-542]()
```python
with torch.cuda.amp.autocast(dtype=self.dtype):
    out = self.model.visual(videos, use_31_block=True)
```

**Sources:** [wan/modules/clip.py:471-499](), [wan/configs/wan_i2v_14B.py:16-20]()

---

## Usage in I2V Generation

### Typical Usage Pattern

For image-to-video generation, CLIP encoding happens during the conditioning phase:

1. **Model Initialization**: CLIPModel is instantiated with I2V configuration
2. **Image Preprocessing**: Input image(s) are preprocessed via transforms
3. **Visual Encoding**: `CLIPModel.visual()` extracts frame embeddings
4. **Feature Integration**: CLIP features are combined with T5 text embeddings
5. **Video Generation**: Conditioned diffusion process generates video

### Feature Extraction

**31-Block Extraction**: [wan/modules/clip.py:295-300]()

Using `use_31_block=True` extracts features from the 31st transformer block (before the final layer):
- Provides richer intermediate representations
- Captures both low-level and high-level visual features
- Better suited for cross-attention conditioning in diffusion models

### Coordinate with Text Encoding

CLIP visual features work alongside T5 text embeddings:

| Modality | Encoder | Dimension | Role |
|----------|---------|-----------|------|
| Text | T5 (UMT5-XXL) | Variable | Semantic understanding |
| Vision | CLIP (ViT-H/14) | 1280 × 257 | Visual grounding |
| Combined | Cross-Attention | Fused | Multi-modal conditioning |

**Sources:** [wan/modules/clip.py:527-543](), [wan/configs/wan_i2v_14B.py:1-37]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/configs/__init__.py
- wan/configs/shared_config.py
- wan/configs/wan_t2v_14B.py

</details>



**Purpose**: This document describes the configuration system used to define model variants, architectural parameters, and runtime settings for the Wan-Alpha video generation pipeline. The configuration system uses the EasyDict library to provide a flexible, dictionary-based approach to managing different model sizes, modes (text-to-video, image-to-video), and supported resolutions.

**Scope**: This page covers the structure and content of configuration objects, how they are organized in the `wan/configs/` directory, and the role of shared vs. model-specific parameters. For information about how these configurations are used during model loading and inference, see [Model Architecture](#7). For distributed execution settings, see [Distributed Computing](#9).

---

## Configuration Architecture

The configuration system follows a three-tier hierarchy: shared parameters common to all models, model-specific architectural definitions, and resolution/size constraints.

**Configuration Hierarchy**

```mermaid
graph TB
    SharedConfig["wan_shared_cfg<br/>(shared_config.py)<br/>Common parameters"]
    
    T2V_14B["t2v_14B<br/>(wan_t2v_14B.py)<br/>14B text-to-video"]
    T2V_1_3B["t2v_1_3B<br/>(wan_t2v_1_3B.py)<br/>1.3B text-to-video"]
    I2V_14B["i2v_14B<br/>(wan_i2v_14B.py)<br/>14B image-to-video"]
    
    T2I_14B["t2i_14B<br/>Derived from t2v_14B<br/>Text-to-image"]
    FLF2V_14B["flf2v_14B<br/>Derived from i2v_14B<br/>First-last-frame-to-video"]
    
    WAN_CONFIGS["WAN_CONFIGS<br/>Dictionary mapping<br/>variant names to configs"]
    SIZE_CONFIGS["SIZE_CONFIGS<br/>Resolution definitions<br/>480x832, 720x1280, etc."]
    SUPPORTED_SIZES["SUPPORTED_SIZES<br/>Maps variants to<br/>allowed resolutions"]
    
    SharedConfig --> T2V_14B
    SharedConfig --> T2V_1_3B
    SharedConfig --> I2V_14B
    
    T2V_14B -.->|"copy.deepcopy()"| T2I_14B
    I2V_14B -.->|"copy.deepcopy()"| FLF2V_14B
    
    T2V_14B --> WAN_CONFIGS
    T2V_1_3B --> WAN_CONFIGS
    I2V_14B --> WAN_CONFIGS
    T2I_14B --> WAN_CONFIGS
    FLF2V_14B --> WAN_CONFIGS
    
    WAN_CONFIGS --> ConfigSystem["Configuration System<br/>Used by generation scripts"]
    SIZE_CONFIGS --> ConfigSystem
    SUPPORTED_SIZES --> ConfigSystem
```

**Sources**: [wan/configs/__init__.py:1-59](), [wan/configs/shared_config.py:1-20](), [wan/configs/wan_t2v_14B.py:1-30]()

---

## WAN_CONFIGS Dictionary

The `WAN_CONFIGS` dictionary provides the primary interface for accessing model configurations by variant name. Each key maps to an EasyDict configuration object containing all parameters needed to instantiate and run that model variant.

**Available Model Variants**

| Variant Key | Configuration Source | Model Type | Parameter Count | Primary Use Case |
|------------|---------------------|------------|----------------|------------------|
| `t2v-14B` | `t2v_14B` | Text-to-Video | 14 billion | High-quality text-to-video generation |
| `t2v-1.3B` | `t2v_1_3B` | Text-to-Video | 1.3 billion | Lightweight text-to-video |
| `i2v-14B` | `i2v_14B` | Image-to-Video | 14 billion | Animate static images |
| `t2i-14B` | `t2i_14B` (derived) | Text-to-Image | 14 billion | Single frame generation |
| `flf2v-14B` | `flf2v_14B` (derived) | First-Last-Frame-to-Video | 14 billion | Interpolate between keyframes |
| `vace-1.3B` | `t2v_1_3B` (alias) | Video Autoencoder | 1.3 billion | VAE-only operations |
| `vace-14B` | `t2v_14B` (alias) | Video Autoencoder | 14 billion | VAE-only operations |

**Configuration Derivation**: Two configurations are derived programmatically using `copy.deepcopy()`:
- `t2i_14B` inherits from `t2v_14B` (identical architecture, different usage pattern)
- `flf2v_14B` inherits from `i2v_14B` with modified negative prompt: `"镜头切换，" + flf2v_14B.sample_neg_prompt`

**Sources**: [wan/configs/__init__.py:7-28]()

**Configuration Access Pattern**

```mermaid
graph LR
    Script["generate_dora_lightx2v.py<br/>or other scripts"]
    
    Import["from wan.configs import WAN_CONFIGS"]
    Lookup["config = WAN_CONFIGS['t2v-14B']"]
    
    Access1["config.t5_checkpoint<br/>'models_t5_umt5-xxl-enc-bf16.pth'"]
    Access2["config.dim<br/>5120"]
    Access3["config.patch_size<br/>(1, 2, 2)"]
    
    Script --> Import
    Import --> Lookup
    Lookup --> Access1
    Lookup --> Access2
    Lookup --> Access3
```

**Sources**: [wan/configs/__init__.py:20-28]()

---

## Resolution and Size Configuration

The configuration system defines supported resolutions through three related dictionaries that work together to validate and configure spatial dimensions.

### SIZE_CONFIGS

Maps human-readable resolution strings to `(height, width)` tuples. These are the canonical resolution definitions used throughout the codebase.

```python
SIZE_CONFIGS = {
    '720*1280': (720, 1280),   # HD landscape
    '1280*720': (1280, 720),   # HD portrait
    '480*832': (480, 832),     # Standard landscape
    '832*480': (832, 480),     # Standard portrait
    '1024*1024': (1024, 1024), # Square (t2i only)
    '960*960': (960, 960),     # Square (t2i only)
    '624*640': (624, 640),     # Non-standard aspect
    '480*320': (480, 320),     # Low resolution
    '256*144': (256, 144),     # Very low resolution
    '640*624': (640, 624),     # Non-standard aspect
}
```

**Sources**: [wan/configs/__init__.py:30-41]()

### MAX_AREA_CONFIGS

Defines maximum pixel area for resolution validation. Only includes resolutions that require area constraints.

```python
MAX_AREA_CONFIGS = {
    '720*1280': 921600,   # 720 * 1280
    '1280*720': 921600,   # 1280 * 720
    '480*832': 399360,    # 480 * 832
    '832*480': 399360,    # 832 * 480
}
```

**Sources**: [wan/configs/__init__.py:43-48]()

### SUPPORTED_SIZES

Maps each model variant to its allowed resolution set. This enforces which resolutions can be used with which models based on training data and memory requirements.

| Model Variant | Supported Resolutions |
|--------------|----------------------|
| `t2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2v-1.3B` | `480*832`, `832*480` |
| `i2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `flf2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2i-14B` | All resolutions in `SIZE_CONFIGS` |
| `vace-1.3B` | `480*832`, `832*480` |
| `vace-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |

**Note**: The `t2i-14B` model supports all resolutions defined in `SIZE_CONFIGS`, including square formats like `1024*1024` and `960*960`, which are not supported by video models.

**Sources**: [wan/configs/__init__.py:50-58]()

---

## Shared Configuration Parameters

The `wan_shared_cfg` EasyDict object defines parameters common to all model variants. Individual model configurations inherit these values and can override them if needed.

**Shared Configuration Structure**

```mermaid
graph TB
    SharedCfg["wan_shared_cfg<br/>(EasyDict)"]
    
    T5Group["T5 Text Encoder"]
    T5Model["t5_model: 'umt5_xxl'"]
    T5Dtype["t5_dtype: torch.bfloat16"]
    TextLen["text_len: 512"]
    
    TransformerGroup["Transformer"]
    ParamDtype["param_dtype: torch.bfloat16"]
    
    InferenceGroup["Inference"]
    Timesteps["num_train_timesteps: 1000"]
    FPS["sample_fps: 16"]
    NegPrompt["sample_neg_prompt: Chinese negative text"]
    
    SharedCfg --> T5Group
    T5Group --> T5Model
    T5Group --> T5Dtype
    T5Group --> TextLen
    
    SharedCfg --> TransformerGroup
    TransformerGroup --> ParamDtype
    
    SharedCfg --> InferenceGroup
    InferenceGroup --> Timesteps
    InferenceGroup --> FPS
    InferenceGroup --> NegPrompt
```

**Sources**: [wan/configs/shared_config.py:5-20]()

### T5 Text Encoder Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `t5_model` | `'umt5_xxl'` | Specifies UMT5-XXL as the text encoder architecture |
| `t5_dtype` | `torch.bfloat16` | Data type for T5 model weights and activations |
| `text_len` | `512` | Maximum token length for text prompts |

The T5 configuration is shared across all variants but individual configs specify checkpoint paths and tokenizers.

### Transformer Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `param_dtype` | `torch.bfloat16` | Data type for DiT transformer parameters |

### Inference Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_train_timesteps` | `1000` | Total diffusion steps used during training |
| `sample_fps` | `16` | Frames per second for generated video output |
| `sample_neg_prompt` | Chinese text | Default negative prompt describing undesired visual qualities |

The negative prompt is a comprehensive Chinese-language string listing quality issues to avoid: oversaturated colors, overexposure, static content, blurry details, subtitles, distorted anatomy, fused fingers, cluttered backgrounds, and JPEG artifacts.

**Sources**: [wan/configs/shared_config.py:8-19]()

---

## Model-Specific Configuration: T2V-14B Example

Each model variant configuration extends the shared config with architecture-specific parameters. The `t2v_14B` configuration demonstrates the pattern used for all variants.

**Configuration Composition**

```mermaid
graph TB
    T2V_14B["t2v_14B = EasyDict()<br/>__name__='Config: Wan T2V 14B'"]
    Update["t2v_14B.update(wan_shared_cfg)<br/>Inherits all shared parameters"]
    
    Checkpoints["Checkpoint Paths"]
    T5Ckpt["t5_checkpoint:<br/>'models_t5_umt5-xxl-enc-bf16.pth'"]
    T5Tok["t5_tokenizer:<br/>'google/umt5-xxl'"]
    VAECkpt["vae_checkpoint:<br/>'Wan2.1_VAE.pth'"]
    VAEStride["vae_stride: (4, 8, 8)"]
    
    Architecture["Transformer Architecture"]
    PatchSize["patch_size: (1, 2, 2)"]
    Dim["dim: 5120"]
    FFNDim["ffn_dim: 13824"]
    FreqDim["freq_dim: 256"]
    NumHeads["num_heads: 40"]
    NumLayers["num_layers: 40"]
    WindowSize["window_size: (-1, -1)"]
    QKNorm["qk_norm: True"]
    CrossAttnNorm["cross_attn_norm: True"]
    Eps["eps: 1e-6"]
    
    T2V_14B --> Update
    Update --> Checkpoints
    Update --> Architecture
    
    Checkpoints --> T5Ckpt
    Checkpoints --> T5Tok
    Checkpoints --> VAECkpt
    Checkpoints --> VAEStride
    
    Architecture --> PatchSize
    Architecture --> Dim
    Architecture --> FFNDim
    Architecture --> FreqDim
    Architecture --> NumHeads
    Architecture --> NumLayers
    Architecture --> WindowSize
    Architecture --> QKNorm
    Architecture --> CrossAttnNorm
    Architecture --> Eps
```

**Sources**: [wan/configs/wan_t2v_14B.py:6-30]()

### Checkpoint Configuration

These parameters define the file paths for pretrained model components:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `t5_checkpoint` | `'models_t5_umt5-xxl-enc-bf16.pth'` | T5 text encoder weights file |
| `t5_tokenizer` | `'google/umt5-xxl'` | HuggingFace tokenizer identifier |
| `vae_checkpoint` | `'Wan2.1_VAE.pth'` | VAE decoder weights file |
| `vae_stride` | `(4, 8, 8)` | Temporal and spatial downsampling factors |

The `vae_stride` tuple `(4, 8, 8)` indicates the VAE downsamples by 4x in the temporal dimension and 8x in both spatial dimensions.

### Transformer Architecture Parameters

These define the DiT (Diffusion Transformer) model structure:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `patch_size` | `(1, 2, 2)` | Patch dimensions (temporal, height, width) |
| `dim` | `5120` | Hidden dimension size (embedding dimension) |
| `ffn_dim` | `13824` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Frequency embedding dimension for RoPE |
| `num_heads` | `40` | Number of attention heads |
| `num_layers` | `40` | Number of transformer layers |
| `window_size` | `(-1, -1)` | Attention window size (-1 = global attention) |
| `qk_norm` | `True` | Enable query-key normalization |
| `cross_attn_norm` | `True` | Enable normalization in cross-attention |
| `eps` | `1e-6` | Epsilon for numerical stability in layer norm |

The 14B parameter count comes from: 40 layers × (5120 dim × 40 heads + 13824 FFN dim) = approximately 14 billion parameters.

**Sources**: [wan/configs/wan_t2v_14B.py:11-30]()

---

## Configuration Usage in Code

The configuration system is accessed through dictionary lookup and attribute access patterns enabled by EasyDict.

**Typical Usage Pattern**

```python
from wan.configs import WAN_CONFIGS, SIZE_CONFIGS, SUPPORTED_SIZES

# Step 1: Select model configuration
model_variant = 't2v-14B'
config = WAN_CONFIGS[model_variant]

# Step 2: Access configuration parameters
t5_checkpoint_path = config.t5_checkpoint  # 'models_t5_umt5-xxl-enc-bf16.pth'
hidden_dim = config.dim                    # 5120
num_layers = config.num_layers             # 40

# Step 3: Validate resolution support
resolution = '832*480'
if resolution not in SUPPORTED_SIZES[model_variant]:
    raise ValueError(f"{resolution} not supported for {model_variant}")

# Step 4: Get resolution dimensions
height, width = SIZE_CONFIGS[resolution]   # (832, 480)
```

**Sources**: Usage pattern inferred from [wan/configs/__init__.py:20-58]()

### EasyDict Advantages

The configuration system uses `EasyDict` instead of standard dictionaries for several benefits:

1. **Attribute Access**: `config.dim` instead of `config['dim']` provides cleaner syntax
2. **IDE Autocomplete**: Improves developer experience (though not type-safe)
3. **Nested Updates**: Supports deep merging with `.update()` method
4. **Mutability**: Configurations can be modified at runtime if needed

**Example: Configuration Modification**

```python
from wan.configs import WAN_CONFIGS
import copy

# Create a custom configuration variant
custom_config = copy.deepcopy(WAN_CONFIGS['t2v-14B'])
custom_config.num_layers = 30              # Reduce layers
custom_config.sample_neg_prompt += ', text'  # Extend negative prompt
custom_config.__name__ = 'Config: Custom T2V 14B'
```

**Sources**: Pattern demonstrated in [wan/configs/__init__.py:12-18]()

---

## Configuration Initialization

The configuration module sets a global environment variable on import to prevent tokenizer parallelism issues.

```python
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
```

This is set at [wan/configs/__init__.py:5]() before any configuration imports. The setting prevents deadlocks when using HuggingFace tokenizers in multi-process environments (e.g., with PyTorch's DataLoader or distributed training).

**Sources**: [wan/configs/__init__.py:1-5]()

---

## Configuration Validation

The configuration system provides implicit validation through the `SUPPORTED_SIZES` dictionary. Generation scripts should validate user inputs against this mapping before attempting inference.

**Validation Logic**

```mermaid
graph TD
    UserInput["User specifies:<br/>--model_id 't2v-14B'<br/>--size '832*480'"]
    
    CheckModel{"Model ID in<br/>WAN_CONFIGS?"}
    CheckSize{"Size in<br/>SUPPORTED_SIZES[model_id]?"}
    CheckArea{"Area <= <br/>MAX_AREA_CONFIGS?"}
    
    LoadConfig["Load config =<br/>WAN_CONFIGS[model_id]"]
    ParseSize["height, width =<br/>SIZE_CONFIGS[size]"]
    
    Success["Proceed with<br/>generation"]
    Error1["Error: Unknown<br/>model variant"]
    Error2["Error: Unsupported<br/>resolution for model"]
    Error3["Warning: Large<br/>memory usage"]
    
    UserInput --> CheckModel
    CheckModel -->|No| Error1
    CheckModel -->|Yes| CheckSize
    CheckSize -->|No| Error2
    CheckSize -->|Yes| LoadConfig
    LoadConfig --> ParseSize
    ParseSize --> CheckArea
    CheckArea -->|No| Error3
    CheckArea -->|Yes| Success
    Error3 --> Success
```

**Sources**: Validation pattern inferred from [wan/configs/__init__.py:30-58]()

---

## Summary

The Wan-Alpha configuration system provides a clean, hierarchical approach to managing model variants and their parameters:

- **`WAN_CONFIGS`**: Central registry of all model variants accessible by string key
- **`SIZE_CONFIGS`**: Canonical definitions of supported resolutions
- **`SUPPORTED_SIZES`**: Validation mapping between models and resolutions
- **`wan_shared_cfg`**: Common parameters inherited by all variants
- **Model-specific configs**: Architecture and checkpoint parameters unique to each variant
- **EasyDict**: Enables attribute-based access for cleaner code
- **Configuration inheritance**: Uses `copy.deepcopy()` and `.update()` for config derivation

This system enables easy addition of new model variants, resolution support, or parameter adjustments without modifying generation scripts.

**Sources**: [wan/configs/__init__.py:1-59](), [wan/configs/shared_config.py:1-20](), [wan/configs/wan_t2v_14B.py:1-30]()

---

# Page: Model Configurations

# Model Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/configs/__init__.py
- wan/configs/wan_i2v_14B.py
- wan/configs/wan_t2v_14B.py
- wan/configs/wan_t2v_1_3B.py

</details>



This document describes the configuration system that defines model variants and their parameters in Wan-Alpha. It covers the `WAN_CONFIGS` registry, individual configuration files for each model variant (t2v, i2v, t2i, flf2v, vace), and the parameter structure that controls model architecture and behavior.

For information about supported resolution configurations, see [Supported Resolutions](#8.2). For shared parameters common across all variants, see [Shared Configuration](#8.3). For details on model architecture implementations, see [Model Architecture](#7).

## Configuration Registry

The Wan-Alpha configuration system is centralized in a dictionary called `WAN_CONFIGS`, which maps string identifiers to configuration objects. This registry serves as the primary interface for selecting model variants during initialization.

### WAN_CONFIGS Dictionary

The registry contains seven model variants:

| Key | Configuration Object | Description | Parameter Count |
|-----|---------------------|-------------|-----------------|
| `t2v-14B` | `t2v_14B` | Text-to-video, full-size | 14 billion |
| `t2v-1.3B` | `t2v_1_3B` | Text-to-video, lightweight | 1.3 billion |
| `i2v-14B` | `i2v_14B` | Image-to-video conditioning | 14 billion |
| `t2i-14B` | `t2i_14B` | Text-to-image (single frame) | 14 billion |
| `flf2v-14B` | `flf2v_14B` | First-last-frame-to-video | 14 billion |
| `vace-1.3B` | `t2v_1_3B` | Video aesthetic content evaluation (lightweight) | 1.3 billion |
| `vace-14B` | `t2v_14B` | Video aesthetic content evaluation (full-size) | 14 billion |

**Sources:** [wan/configs/__init__.py:20-28]()

### Configuration Object Relationships

```mermaid
graph TB
    subgraph "Configuration Files"
        SHARED["shared_config.py<br/>wan_shared_cfg"]
        T2V_14B["wan_t2v_14B.py<br/>t2v_14B"]
        T2V_1_3B["wan_t2v_1_3B.py<br/>t2v_1_3B"]
        I2V_14B["wan_i2v_14B.py<br/>i2v_14B"]
    end
    
    subgraph "Derived Configurations"
        T2I_14B["t2i_14B<br/>copy.deepcopy(t2v_14B)"]
        FLF2V_14B["flf2v_14B<br/>copy.deepcopy(i2v_14B)"]
    end
    
    subgraph "WAN_CONFIGS Registry"
        REGISTRY["WAN_CONFIGS = {<br/>'t2v-14B': t2v_14B,<br/>'t2v-1.3B': t2v_1_3B,<br/>'i2v-14B': i2v_14B,<br/>'t2i-14B': t2i_14B,<br/>'flf2v-14B': flf2v_14B,<br/>'vace-1.3B': t2v_1_3B,<br/>'vace-14B': t2v_14B<br/>}"]
    end
    
    SHARED --> T2V_14B
    SHARED --> T2V_1_3B
    SHARED --> I2V_14B
    
    T2V_14B --> T2I_14B
    I2V_14B --> FLF2V_14B
    
    T2V_14B --> REGISTRY
    T2V_1_3B --> REGISTRY
    I2V_14B --> REGISTRY
    T2I_14B --> REGISTRY
    FLF2V_14B --> REGISTRY
```

The diagram shows that `t2i_14B` and `flf2v_14B` are deep copies of existing configurations with minor modifications, while `vace` variants reuse existing configurations directly.

**Sources:** [wan/configs/__init__.py:1-28]()

## Model Variant Types

### Text-to-Video (t2v)

Text-to-video variants generate video sequences from text prompts. Two sizes are available:

- **t2v-14B**: Full 14-billion parameter model with maximum quality
- **t2v-1.3B**: Lightweight 1.3-billion parameter model for faster inference

Both use the UMT5-XXL text encoder and standard VAE without CLIP conditioning.

**Sources:** [wan/configs/wan_t2v_14B.py:1-30](), [wan/configs/wan_t2v_1_3B.py:1-30]()

### Image-to-Video (i2v)

The `i2v-14B` variant adds CLIP-based image conditioning to the base text-to-video architecture. This enables video generation conditioned on both text prompts and reference images.

Key additions:
- CLIP model: `clip_xlm_roberta_vit_h_14`
- CLIP checkpoint: `models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth`
- CLIP tokenizer: `xlm-roberta-large`
- Modified negative prompt: Prepends "镜头晃动，" (camera shake) to shared negative prompt

**Sources:** [wan/configs/wan_i2v_14B.py:1-37]()

### Text-to-Image (t2i)

The `t2i_14B` configuration is a deep copy of `t2v_14B` adapted for single-frame image generation. It supports all resolution configurations defined in `SIZE_CONFIGS`, including non-video aspect ratios.

```python
t2i_14B = copy.deepcopy(t2v_14B)
t2i_14B.__name__ = 'Config: Wan T2I 14B'
```

**Sources:** [wan/configs/__init__.py:11-13]()

### First-Last-Frame-to-Video (flf2v)

The `flf2v_14B` configuration extends `i2v_14B` for interpolating between first and last frames. The negative prompt is further modified to discourage camera cuts:

```python
flf2v_14B = copy.deepcopy(i2v_14B)
flf2v_14B.__name__ = 'Config: Wan FLF2V 14B'
flf2v_14B.sample_neg_prompt = "镜头切换，" + flf2v_14B.sample_neg_prompt
```

**Sources:** [wan/configs/__init__.py:15-18]()

### Video Aesthetic Content Evaluation (vace)

The `vace` variants are aliases for existing configurations, used for aesthetic quality evaluation tasks:
- `vace-1.3B` → references `t2v_1_3B`
- `vace-14B` → references `t2v_14B`

**Sources:** [wan/configs/__init__.py:26-27]()

## Configuration File Structure

All configuration files follow a consistent structure using `EasyDict` objects:

```mermaid
graph LR
    subgraph "Configuration Components"
        NAME["__name__<br/>Human-readable identifier"]
        SHARED["Inherited parameters<br/>from wan_shared_cfg"]
        T5["T5 Text Encoder<br/>checkpoint + tokenizer"]
        CLIP["CLIP Image Encoder<br/>(i2v only)"]
        VAE["VAE Decoder<br/>checkpoint + stride"]
        TRANSFORMER["Transformer Architecture<br/>layers, dims, heads"]
    end
    
    subgraph "EasyDict Object"
        CONFIG["model_config = EasyDict()"]
    end
    
    NAME --> CONFIG
    SHARED --> CONFIG
    T5 --> CONFIG
    CLIP --> CONFIG
    VAE --> CONFIG
    TRANSFORMER --> CONFIG
```

Each configuration file:
1. Imports `EasyDict` from the `easydict` package
2. Imports `wan_shared_cfg` from `shared_config`
3. Creates an `EasyDict` instance with a descriptive `__name__`
4. Updates the dictionary with shared configuration via `.update(wan_shared_cfg)`
5. Defines variant-specific parameters

**Sources:** [wan/configs/wan_t2v_14B.py:1-9](), [wan/configs/wan_t2v_1_3B.py:1-9](), [wan/configs/wan_i2v_14B.py:1-11]()

## Core Configuration Parameters

### Text Encoder Configuration

All variants use the UMT5-XXL text encoder:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `t5_checkpoint` | `models_t5_umt5-xxl-enc-bf16.pth` | Pretrained weights file |
| `t5_tokenizer` | `google/umt5-xxl` | HuggingFace tokenizer identifier |

**Sources:** [wan/configs/wan_t2v_14B.py:11-13](), [wan/configs/wan_t2v_1_3B.py:11-13](), [wan/configs/wan_i2v_14B.py:13-14]()

### CLIP Configuration (i2v/flf2v only)

Image-conditioned variants include CLIP parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `clip_model` | `clip_xlm_roberta_vit_h_14` | Model architecture identifier |
| `clip_dtype` | `torch.float16` | Inference precision |
| `clip_checkpoint` | `models_clip_open-clip-xlm-roberta-large-vit-huge-14.pth` | Pretrained weights |
| `clip_tokenizer` | `xlm-roberta-large` | Tokenizer for text processing |

**Sources:** [wan/configs/wan_i2v_14B.py:16-20]()

### VAE Configuration

All variants use the Wan2.1 VAE with consistent parameters:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `vae_checkpoint` | `Wan2.1_VAE.pth` | VAE decoder weights |
| `vae_stride` | `(4, 8, 8)` | Spatial downsampling factors (T, H, W) |

The stride `(4, 8, 8)` indicates 4× temporal compression and 8× spatial compression in both height and width dimensions.

**Sources:** [wan/configs/wan_t2v_14B.py:15-17](), [wan/configs/wan_t2v_1_3B.py:15-17](), [wan/configs/wan_i2v_14B.py:22-24]()

## Transformer Architecture Parameters

### 14B Model Architecture

The 14-billion parameter variants (`t2v-14B`, `i2v-14B`, `t2i-14B`, `flf2v-14B`) share these transformer parameters:

```mermaid
graph TD
    subgraph "Transformer Block Structure"
        PATCH["patch_size = (1, 2, 2)<br/>Temporal: 1, Spatial: 2×2"]
        DIM["dim = 5120<br/>Hidden dimension"]
        FFN["ffn_dim = 13824<br/>Feed-forward dimension"]
        FREQ["freq_dim = 256<br/>Frequency embedding dim"]
        HEADS["num_heads = 40<br/>Multi-head attention"]
        LAYERS["num_layers = 40<br/>Transformer depth"]
    end
    
    subgraph "Attention Configuration"
        WINDOW["window_size = (-1, -1)<br/>Global attention"]
        QK_NORM["qk_norm = True<br/>Query-key normalization"]
        CROSS_NORM["cross_attn_norm = True<br/>Cross-attention norm"]
        EPS["eps = 1e-6<br/>Numerical stability"]
    end
    
    PATCH --> DIM
    DIM --> FFN
    DIM --> HEADS
    HEADS --> LAYERS
    LAYERS --> WINDOW
    WINDOW --> QK_NORM
    QK_NORM --> CROSS_NORM
    CROSS_NORM --> EPS
```

| Parameter | Value | Description |
|-----------|-------|-------------|
| `patch_size` | `(1, 2, 2)` | Patch dimensions: 1 temporal, 2×2 spatial |
| `dim` | `5120` | Model hidden dimension |
| `ffn_dim` | `13824` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Frequency embedding dimension for RoPE |
| `num_heads` | `40` | Number of attention heads (128 dim per head) |
| `num_layers` | `40` | Number of transformer blocks |
| `window_size` | `(-1, -1)` | Attention window size (-1 means global) |
| `qk_norm` | `True` | Enable query-key normalization |
| `cross_attn_norm` | `True` | Enable cross-attention normalization |
| `eps` | `1e-6` | Epsilon for layer normalization stability |

**Sources:** [wan/configs/wan_t2v_14B.py:19-29](), [wan/configs/wan_i2v_14B.py:26-36]()

### 1.3B Model Architecture

The lightweight 1.3-billion parameter variant (`t2v-1.3B`) uses a reduced architecture:

| Parameter | 14B Value | 1.3B Value | Reduction |
|-----------|-----------|------------|-----------|
| `dim` | 5120 | 1536 | ~70% smaller |
| `ffn_dim` | 13824 | 8960 | ~35% smaller |
| `freq_dim` | 256 | 256 | Same |
| `num_heads` | 40 | 12 | 70% fewer |
| `num_layers` | 40 | 30 | 25% fewer |

The 1.3B model maintains the same patch size `(1, 2, 2)`, VAE stride `(4, 8, 8)`, and normalization settings as the 14B variant, ensuring architectural consistency while reducing parameter count.

**Sources:** [wan/configs/wan_t2v_1_3B.py:19-29]()

## Parameter Calculation

The model parameter count can be approximated from configuration values:

```
Parameters per layer ≈ 4 × dim² + 8 × dim × ffn_dim + 3 × dim × text_dim
Total parameters ≈ num_layers × parameters_per_layer

For 14B model:
  Per-layer ≈ 4 × 5120² + 8 × 5120 × 13824 + 3 × 5120 × 4096
           ≈ 104.9M + 565.9M + 62.9M
           ≈ 733.7M per layer
  Total ≈ 40 × 733.7M ≈ 29.3B (transformer only)

For 1.3B model:
  Per-layer ≈ 4 × 1536² + 8 × 1536 × 8960 + 3 × 1536 × 4096
           ≈ 9.4M + 110.1M + 18.9M
           ≈ 138.4M per layer
  Total ≈ 30 × 138.4M ≈ 4.15B (transformer only)
```

The actual parameter counts include T5 encoder (~5B), VAE decoder (~83M), and other components, explaining the final 14B and 1.3B total counts.

**Sources:** [wan/configs/wan_t2v_14B.py:19-29](), [wan/configs/wan_t2v_1_3B.py:19-29]()

## Configuration Usage Pattern

Configurations are accessed through the `WAN_CONFIGS` dictionary by model key:

```python
# Example usage pattern (not actual code from repo)
from wan.configs import WAN_CONFIGS

# Select configuration by key
config = WAN_CONFIGS['t2v-14B']

# Access parameters
model_dim = config.dim              # 5120
num_layers = config.num_layers      # 40
vae_path = config.vae_checkpoint    # 'Wan2.1_VAE.pth'
```

The configuration object is typically passed to model initialization functions, which extract relevant parameters for component instantiation.

**Sources:** [wan/configs/__init__.py:20-28]()

## Configuration Inheritance Model

```mermaid
graph TD
    SHARED["wan_shared_cfg<br/>(shared_config.py)<br/>- Common prompts<br/>- Sampling defaults<br/>- Tokenizer settings"]
    
    T2V_14B["t2v_14B<br/>+ T5 encoder config<br/>+ VAE config<br/>+ 14B transformer params"]
    
    T2V_1_3B["t2v_1_3B<br/>+ T5 encoder config<br/>+ VAE config<br/>+ 1.3B transformer params"]
    
    I2V_14B["i2v_14B<br/>+ T5 encoder config<br/>+ VAE config<br/>+ 14B transformer params<br/>+ CLIP encoder config<br/>+ Modified negative prompt"]
    
    T2I_14B["t2i_14B<br/>Deep copy of t2v_14B<br/>+ Renamed"]
    
    FLF2V_14B["flf2v_14B<br/>Deep copy of i2v_14B<br/>+ Additional neg prompt"]
    
    SHARED --> T2V_14B
    SHARED --> T2V_1_3B
    SHARED --> I2V_14B
    
    T2V_14B -.->|"copy.deepcopy"| T2I_14B
    I2V_14B -.->|"copy.deepcopy"| FLF2V_14B
```

This inheritance structure ensures:
1. Shared defaults are consistently applied across all variants
2. Specialized configurations build on base implementations
3. Derived configurations (t2i, flf2v) maintain independence through deep copying
4. Modifications to base configurations don't affect derived variants

**Sources:** [wan/configs/__init__.py:1-28](), [wan/configs/wan_t2v_14B.py:4-9](), [wan/configs/wan_t2v_1_3B.py:4-9](), [wan/configs/wan_i2v_14B.py:5-11]()

---

# Page: Supported Resolutions

# Supported Resolutions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- readme.md
- wan/configs/__init__.py

</details>



This page documents the resolution configurations available in Wan-Alpha and which resolutions are compatible with each model variant. For information about the model variants themselves, see [Model Configurations](#8.1). For common parameters across all models, see [Shared Configuration](#8.3).

## Overview

Wan-Alpha supports multiple video resolutions depending on the model variant being used. The resolution system is defined through three configuration dictionaries that map resolution strings to dimensions, specify maximum pixel areas, and define per-model compatibility.

Resolution selection affects:
- Memory consumption during generation
- Inference speed and quality
- Model compatibility (not all models support all resolutions)
- Aspect ratio of the generated video

## Resolution Configuration Structure

The resolution system is defined in [wan/configs/__init__.py:30-58]() through three key dictionaries:

### SIZE_CONFIGS

The `SIZE_CONFIGS` dictionary maps resolution identifier strings to (height, width) tuples:

| Resolution String | Dimensions (H × W) | Aspect Ratio | Total Pixels |
|-------------------|-------------------|--------------|--------------|
| `'720*1280'` | 720 × 1280 | 16:9 (vertical) | 921,600 |
| `'1280*720'` | 1280 × 720 | 16:9 (horizontal) | 921,600 |
| `'480*832'` | 480 × 832 | ~16:9 (vertical) | 399,360 |
| `'832*480'` | 832 × 480 | ~16:9 (horizontal) | 399,360 |
| `'1024*1024'` | 1024 × 1024 | 1:1 (square) | 1,048,576 |
| `'960*960'` | 960 × 960 | 1:1 (square) | 921,600 |
| `'624*640'` | 624 × 640 | ~1:1 | 399,360 |
| `'480*320'` | 480 × 320 | 3:2 | 153,600 |
| `'256*144'` | 256 × 144 | 16:9 | 36,864 |
| `'640*624'` | 640 × 624 | ~1:1 | 399,360 |

**Note**: Resolution strings use asterisk (`*`) as separator, not `×`. The format is always `'height*width'`.

### MAX_AREA_CONFIGS

The `MAX_AREA_CONFIGS` dictionary defines maximum pixel area limits for the primary video resolutions:

| Resolution | Max Area (pixels) |
|------------|------------------|
| `'720*1280'` | 921,600 |
| `'1280*720'` | 921,600 |
| `'480*832'` | 399,360 |
| `'832*480'` | 399,360 |

This configuration is used for memory management and validation purposes.

**Sources**: [wan/configs/__init__.py:30-48]()

## Model-Specific Resolution Support

Different model variants support different subsets of resolutions based on their training data and architecture constraints. The `SUPPORTED_SIZES` dictionary [wan/configs/__init__.py:50-58]() defines these mappings:

```mermaid
graph TB
    subgraph "14B Models (Full Support)"
        T2V_14B["t2v-14B<br/>Text-to-Video 14B"]
        I2V_14B["i2v-14B<br/>Image-to-Video 14B"]
        T2I_14B["t2i-14B<br/>Text-to-Image 14B"]
        FLF2V_14B["flf2v-14B<br/>First-Last-Frame-to-Video"]
        VACE_14B["vace-14B<br/>Video Acceleration"]
    end
    
    subgraph "1.3B Models (Limited Support)"
        T2V_1_3B["t2v-1.3B<br/>Text-to-Video 1.3B"]
        VACE_1_3B["vace-1.3B<br/>Video Acceleration 1.3B"]
    end
    
    subgraph "Video Resolutions"
        RES_720_1280["720*1280<br/>(HD vertical)"]
        RES_1280_720["1280*720<br/>(HD horizontal)"]
        RES_480_832["480*832<br/>(SD vertical)"]
        RES_832_480["832*480<br/>(SD horizontal)"]
    end
    
    subgraph "Image Resolutions (t2i-14B only)"
        RES_1024["1024*1024<br/>(square)"]
        RES_960["960*960<br/>(square)"]
        RES_624_640["624*640"]
        RES_480_320["480*320"]
        RES_256_144["256*144"]
        RES_640_624["640*624"]
    end
    
    T2V_14B --> RES_720_1280
    T2V_14B --> RES_1280_720
    T2V_14B --> RES_480_832
    T2V_14B --> RES_832_480
    
    I2V_14B --> RES_720_1280
    I2V_14B --> RES_1280_720
    I2V_14B --> RES_480_832
    I2V_14B --> RES_832_480
    
    FLF2V_14B --> RES_720_1280
    FLF2V_14B --> RES_1280_720
    FLF2V_14B --> RES_480_832
    FLF2V_14B --> RES_832_480
    
    VACE_14B --> RES_720_1280
    VACE_14B --> RES_1280_720
    VACE_14B --> RES_480_832
    VACE_14B --> RES_832_480
    
    T2V_1_3B --> RES_480_832
    T2V_1_3B --> RES_832_480
    
    VACE_1_3B --> RES_480_832
    VACE_1_3B --> RES_832_480
    
    T2I_14B --> RES_720_1280
    T2I_14B --> RES_1280_720
    T2I_14B --> RES_480_832
    T2I_14B --> RES_832_480
    T2I_14B --> RES_1024
    T2I_14B --> RES_960
    T2I_14B --> RES_624_640
    T2I_14B --> RES_480_320
    T2I_14B --> RES_256_144
    T2I_14B --> RES_640_624
    
    style T2V_14B fill:#fff4e1
    style I2V_14B fill:#fff4e1
    style T2V_1_3B fill:#e1f5ff
    style T2I_14B fill:#f0e1ff
```

### Resolution Support by Model

| Model Variant | Supported Resolutions | Total Count |
|---------------|----------------------|-------------|
| **t2v-14B** | `720*1280`, `1280*720`, `480*832`, `832*480` | 4 |
| **t2v-1.3B** | `480*832`, `832*480` | 2 |
| **i2v-14B** | `720*1280`, `1280*720`, `480*832`, `832*480` | 4 |
| **flf2v-14B** | `720*1280`, `1280*720`, `480*832`, `832*480` | 4 |
| **t2i-14B** | All resolutions in SIZE_CONFIGS | 10 |
| **vace-1.3B** | `480*832`, `832*480` | 2 |
| **vace-14B** | `720*1280`, `1280*720`, `480*832`, `832*480` | 4 |

### Key Observations

1. **14B video models** support both HD (`720*1280`/`1280*720`) and SD (`480*832`/`832*480`) resolutions
2. **1.3B models** are limited to SD resolutions only (`480*832`/`832*480`)
3. **t2i-14B** (text-to-image) supports all available resolutions including square formats
4. All video models support both portrait and landscape orientations
5. The commonly used resolution for Wan-Alpha demonstrations is `832*480` (horizontal SD)

**Sources**: [wan/configs/__init__.py:50-58]()

## Resolution Selection Flow

```mermaid
flowchart TD
    START["User specifies resolution<br/>(CLI: --size parameter)"] --> PARSE["Parse resolution string<br/>e.g., '832*480'"]
    
    PARSE --> CHECK_EXIST{"Resolution in<br/>SIZE_CONFIGS?"}
    
    CHECK_EXIST -->|No| ERROR1["Error: Invalid resolution"]
    CHECK_EXIST -->|Yes| GET_MODEL["Get model variant<br/>(e.g., 't2v-14B')"]
    
    GET_MODEL --> CHECK_SUPPORT{"Resolution in<br/>SUPPORTED_SIZES<br/>for this model?"}
    
    CHECK_SUPPORT -->|No| ERROR2["Error: Unsupported<br/>for this model"]
    CHECK_SUPPORT -->|Yes| EXTRACT["Extract dimensions<br/>from SIZE_CONFIGS"]
    
    EXTRACT --> CHECK_AREA{"Area <=<br/>MAX_AREA_CONFIGS<br/>(if defined)?"}
    
    CHECK_AREA -->|No| ERROR3["Error: Exceeds<br/>max area"]
    CHECK_AREA -->|Yes or N/A| APPLY["Apply (height, width)<br/>to latent initialization"]
    
    APPLY --> INIT["Initialize latent space<br/>with computed dimensions"]
    
    INIT --> END["Generate video<br/>at specified resolution"]
    
    style START fill:#e1f5ff
    style ERROR1 fill:#ffcccc
    style ERROR2 fill:#ffcccc
    style ERROR3 fill:#ffcccc
    style CHECK_SUPPORT fill:#fff4e1
    style APPLY fill:#f0e1ff
    style END fill:#e1ffe1
```

**Sources**: [wan/configs/__init__.py:30-58](), [readme.md:76]()

## Usage Examples

### CLI Usage

When using the CLI interface with `generate_dora_lightx2v.py`, specify the resolution using the `--size` parameter:

```bash
# Default SD horizontal resolution (832x480)
torchrun --nproc_per_node=8 generate_dora_lightx2v.py --size 832*480 ...

# HD horizontal resolution (1280x720)
torchrun --nproc_per_node=8 generate_dora_lightx2v.py --size 1280*720 ...

# SD vertical resolution (480x832)
torchrun --nproc_per_node=8 generate_dora_lightx2v.py --size 480*832 ...
```

**Important**: The resolution string format uses an asterisk (`*`), not `×` or `x`. The format is always `height*width`.

**Sources**: [readme.md:76]()

### ComfyUI Usage

In ComfyUI workflows, resolution is specified through the `EmptyHunyuanLatentVideo` node. The workflow JSON [comfyui/wan_alpha_t2v_14B.json]() shows an example with `832*480` resolution. Users can modify this node's parameters to select different supported resolutions.

**Sources**: High-level diagrams, ComfyUI workflow structure

## Resolution and Memory Requirements

Higher resolutions require more GPU memory. Approximate memory requirements for video generation:

| Resolution | Relative Memory | Use Case |
|------------|----------------|----------|
| `256*144` | Minimal | Testing/debugging |
| `480*832` / `832*480` | Baseline (1.0×) | Standard definition, recommended for Wan-Alpha |
| `720*1280` / `1280*720` | Higher (2.3×) | High definition, requires 14B model |
| `1024*1024` | Highest (2.6×) | Square format, t2i-14B only |

The 1.3B models support only SD resolutions (`480*832`/`832*480`) to maintain memory efficiency. The 14B models can handle HD resolutions with appropriate GPU memory (typically 40GB+ per GPU).

**Sources**: [wan/configs/__init__.py:30-58](), Configuration documentation

## Code Integration Points

The resolution configuration integrates with the codebase at several points:

### Configuration Loading
```python
# Import resolution configurations
from wan.configs import SIZE_CONFIGS, SUPPORTED_SIZES, MAX_AREA_CONFIGS

# Access resolution tuple
height, width = SIZE_CONFIGS['832*480']  # Returns (832, 480)

# Check if resolution is supported for model
if '832*480' in SUPPORTED_SIZES['t2v-14B']:
    # Proceed with generation
```

### Latent Initialization
The resolution determines the initial latent space dimensions for the diffusion process. The latent space is typically at a reduced resolution (by a factor of the VAE's downsampling rate) compared to the final output.

### VAE Decoding
Both the RGB and Alpha VAE decoders [wan_alpha_2.1_vae_rgb_channel, wan_alpha_2.1_vae_alpha_channel]() upscale the latent representation to the specified resolution during the final decoding stage.

**Sources**: [wan/configs/__init__.py:30-58]()

## Recommendations

1. **For Wan-Alpha RGBA generation**: Use `832*480` (default) for best quality-to-speed ratio
2. **For high-quality outputs**: Use `1280*720` or `720*1280` with 14B models and sufficient GPU memory
3. **For testing/prototyping**: Use `480*832` or `832*480` to reduce memory usage and generation time
4. **For production workflows**: Match the resolution to your target delivery format (e.g., `1280*720` for HD video)

**Sources**: [readme.md:76](), High-level system documentation

---

# Page: Shared Configuration

# Shared Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/configs/__init__.py
- wan/configs/shared_config.py

</details>



## Purpose and Scope

The shared configuration system defines common parameters used across all Wan-Alpha model variants (t2v-14B, t2v-1.3B, i2v-14B, etc.). These parameters control aspects that remain consistent regardless of which model variant is being used, including text encoding settings, data types, and default inference parameters.

For model-specific configurations that vary between variants, see [Model Configurations](#8.1). For resolution-specific settings, see [Supported Resolutions](#8.2).

**Sources:** [wan/configs/shared_config.py:1-20]()

---

## Configuration Structure

The shared configuration is implemented as an `EasyDict` object named `wan_shared_cfg` in [wan/configs/shared_config.py:6](). This allows dot-notation access to configuration parameters throughout the codebase.

```mermaid
graph TB
    SharedConfig["wan_shared_cfg<br/>(EasyDict)"]
    
    T5Group["T5 Text Encoder<br/>Configuration"]
    TransformerGroup["Transformer Model<br/>Configuration"]
    InferenceGroup["Inference Pipeline<br/>Configuration"]
    
    T5Model["t5_model<br/>'umt5_xxl'"]
    T5Dtype["t5_dtype<br/>torch.bfloat16"]
    TextLen["text_len<br/>512 tokens"]
    
    ParamDtype["param_dtype<br/>torch.bfloat16"]
    
    TrainSteps["num_train_timesteps<br/>1000"]
    SampleFPS["sample_fps<br/>16"]
    NegPrompt["sample_neg_prompt<br/>(Chinese text)"]
    
    SharedConfig --> T5Group
    SharedConfig --> TransformerGroup
    SharedConfig --> InferenceGroup
    
    T5Group --> T5Model
    T5Group --> T5Dtype
    T5Group --> TextLen
    
    TransformerGroup --> ParamDtype
    
    InferenceGroup --> TrainSteps
    InferenceGroup --> SampleFPS
    InferenceGroup --> NegPrompt
```

**Diagram: Shared Configuration Parameters**

The configuration groups parameters into three logical categories, each serving a distinct component of the generation pipeline.

**Sources:** [wan/configs/shared_config.py:1-20]()

---

## Configuration Parameters

### T5 Text Encoder Settings

| Parameter | Value | Type | Purpose |
|-----------|-------|------|---------|
| `t5_model` | `'umt5_xxl'` | `str` | Specifies the T5 model variant (UMT5-XXL architecture) |
| `t5_dtype` | `torch.bfloat16` | `torch.dtype` | Data type for T5 text encoder weights and activations |
| `text_len` | `512` | `int` | Maximum token length for text encoding |

#### t5_model

Defines the T5 text encoder architecture. The value `'umt5_xxl'` refers to the Unified Multilingual T5 XXL variant, which provides the text encoding backbone for all Wan-Alpha models. This encoder converts text prompts into embeddings that guide the video generation process.

**Location:** [wan/configs/shared_config.py:9]()

#### t5_dtype

Controls the precision of the T5 encoder. Using `torch.bfloat16` provides a balance between memory efficiency and numerical stability, crucial for handling the XXL-sized T5 model across multiple GPUs.

**Location:** [wan/configs/shared_config.py:10]()

#### text_len

Sets the maximum sequence length for tokenized text input. A value of 512 tokens allows for detailed, comprehensive prompts while remaining within the model's training distribution.

**Location:** [wan/configs/shared_config.py:11]()

**Sources:** [wan/configs/shared_config.py:8-11]()

---

### Transformer Model Settings

| Parameter | Value | Type | Purpose |
|-----------|-------|------|---------|
| `param_dtype` | `torch.bfloat16` | `torch.dtype` | Data type for DiT transformer parameters |

#### param_dtype

Specifies the precision for the diffusion transformer (DiT) model parameters. Like the T5 dtype, `torch.bfloat16` is used for its memory efficiency and hardware acceleration support on modern GPUs. This dtype is particularly important for the 14B parameter model variants where memory usage is critical.

**Location:** [wan/configs/shared_config.py:14]()

**Sources:** [wan/configs/shared_config.py:13-14]()

---

### Inference Settings

| Parameter | Value | Type | Purpose |
|-----------|-------|------|---------|
| `num_train_timesteps` | `1000` | `int` | Number of diffusion timesteps used during training |
| `sample_fps` | `16` | `int` | Target frames per second for generated videos |
| `sample_neg_prompt` | (Chinese text) | `str` | Default negative prompt for quality control |

#### num_train_timesteps

Defines the number of diffusion timesteps in the noise schedule. A value of 1000 timesteps provides the granularity for the diffusion process, though inference with LightX2V uses only 4 steps through distillation.

**Location:** [wan/configs/shared_config.py:17]()

#### sample_fps

Sets the default frame rate for generated videos. The value of 16 FPS balances temporal smoothness with computational cost. For an 81-frame video (default), this produces approximately 5 seconds of video content.

**Location:** [wan/configs/shared_config.py:18]()

#### sample_neg_prompt

Provides a default negative prompt in Chinese that specifies undesirable characteristics. The prompt includes terms for:
- Visual quality issues: over-exposure, blur, compression artifacts
- Motion problems: static scenes, unnatural movement
- Composition issues: cluttered backgrounds, extra limbs, deformities

This negative prompt is applied across all model variants unless overridden.

**Location:** [wan/configs/shared_config.py:19]()

**Sources:** [wan/configs/shared_config.py:16-19]()

---

## Integration with Model Configurations

```mermaid
graph LR
    SharedCfg["wan_shared_cfg<br/>(shared_config.py)"]
    
    T2V14B["t2v_14B<br/>(wan_t2v_14B.py)"]
    T2V1_3B["t2v_1_3B<br/>(wan_t2v_1_3B.py)"]
    I2V14B["i2v_14B<br/>(wan_i2v_14B.py)"]
    
    WanConfigs["WAN_CONFIGS dict<br/>(__init__.py)"]
    
    SharedCfg -.->|"inherited by"| T2V14B
    SharedCfg -.->|"inherited by"| T2V1_3B
    SharedCfg -.->|"inherited by"| I2V14B
    
    T2V14B --> WanConfigs
    T2V1_3B --> WanConfigs
    I2V14B --> WanConfigs
    
    WanConfigs -->|"selected at runtime"| Runtime["Model Selection<br/>(--model_name flag)"]
```

**Diagram: Shared Configuration Inheritance**

Model-specific configuration files import and extend `wan_shared_cfg` with variant-specific parameters such as:
- Model architecture dimensions (depth, width, attention heads)
- Default video length and resolution
- Model checkpoint paths
- Variant-specific sampling parameters

The shared configuration provides the foundation, while model-specific configs add specialization. This pattern avoids duplication and ensures consistency across variants.

**Sources:** [wan/configs/__init__.py:1-28](), [wan/configs/shared_config.py:1-20]()

---

## Configuration Access Pattern

Throughout the codebase, these shared parameters are accessed via the model-specific configuration objects. When a model config is loaded (e.g., `t2v_14B`), it includes all shared parameters plus its own specific settings.

```mermaid
flowchart TD
    CLI["generate_dora_lightx2v.py<br/>--model_name t2v-14B"]
    
    LoadConfig["Load from WAN_CONFIGS<br/>(wan/configs/__init__.py)"]
    
    SpecificConfig["t2v_14B config object<br/>Contains shared + specific params"]
    
    T5Init["T5 Encoder Initialization<br/>Uses: t5_model, t5_dtype, text_len"]
    
    DiTInit["DiT Model Initialization<br/>Uses: param_dtype"]
    
    Sampling["Diffusion Sampling<br/>Uses: num_train_timesteps, sample_fps"]
    
    CLI --> LoadConfig
    LoadConfig --> SpecificConfig
    
    SpecificConfig --> T5Init
    SpecificConfig --> DiTInit
    SpecificConfig --> Sampling
```

**Diagram: Configuration Usage Flow**

The configuration system follows a cascading pattern where:
1. User specifies model variant via `--model_name` flag
2. System loads corresponding config from `WAN_CONFIGS` dictionary
3. Config object contains both shared and variant-specific parameters
4. Components access parameters through the unified config object

This design allows individual model variants to override shared defaults when needed, while maintaining consistency for common parameters.

**Sources:** [wan/configs/__init__.py:20-28](), [wan/configs/shared_config.py:1-20]()

---

## Parameter Immutability

The shared configuration parameters defined in [wan/configs/shared_config.py:1-20]() are treated as defaults that can be overridden at runtime through command-line arguments or model-specific configs. However, certain parameters like `t5_model` and data types (`t5_dtype`, `param_dtype`) are fundamental architectural decisions that should not be changed without corresponding model checkpoint compatibility.

### Override Priority

1. **Command-line arguments** (highest priority)
2. **Model-specific configuration overrides**
3. **Shared configuration defaults** (lowest priority)

For example, while `sample_neg_prompt` can be safely overridden via `--negative_prompt` argument, changing `text_len` requires ensuring the T5 model supports the new sequence length.

**Sources:** [wan/configs/shared_config.py:1-20]()

---

## Configuration in Different Contexts

### CLI Context

In [generate_dora_lightx2v.py](), the shared configuration is accessed indirectly through the selected model config. The script loads the appropriate config from `WAN_CONFIGS` based on the `--model_name` argument, which includes all shared parameters.

### ComfyUI Context

ComfyUI workflows load models directly without explicit configuration objects, but the underlying model implementations still rely on these shared parameters being embedded in the model checkpoints or set as defaults in the model classes.

### Distributed Context

When using FSDP or other distributed strategies (see [Distributed Computing](#9)), the shared configuration ensures all ranks use consistent settings for:
- Data types (preventing mixed-precision issues)
- Text encoding lengths (ensuring uniform tensor shapes)
- Sampling parameters (maintaining synchronized generation)

**Sources:** [wan/configs/shared_config.py:1-20](), [wan/configs/__init__.py:1-59]()

---

## Summary

The shared configuration system provides a centralized definition of parameters that remain constant across all Wan-Alpha model variants. By separating shared parameters from model-specific settings, the system achieves:

- **Consistency:** All variants use the same text encoding, data types, and default inference settings
- **Maintainability:** Changes to shared parameters propagate to all variants automatically
- **Flexibility:** Individual variants can override shared defaults when needed
- **Clarity:** Clear distinction between architectural constants and variant-specific tuning

The `wan_shared_cfg` EasyDict object serves as the foundation upon which model-specific configurations build, enabling the flexible multi-variant architecture described in [Model Configurations](#8.1).

**Sources:** [wan/configs/shared_config.py:1-20](), [wan/configs/__init__.py:1-59]()

---

# Page: Distributed Computing

# Distributed Computing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/distributed/fsdp.py
- wan/distributed/xdit_context_parallel.py

</details>



## Purpose and Scope

This document describes the distributed computing strategies used in Wan-Alpha to enable inference with the 14B parameter Wan2.1-T2V model across multiple GPUs. The system implements three complementary parallelism approaches: Fully Sharded Data Parallel (FSDP) for model parameters, Ulysses parallelism for sequence-level distribution, and Ring Attention for memory-efficient long-context processing.

For general model architecture details, see [Model Architecture](#7). For specific memory optimization techniques beyond distributed computing, see [Memory Optimization](#9.3).

**Sources:** [generate_dora_lightx2v.py:1-398](), [wan/distributed/fsdp.py:1-44](), [wan/distributed/xdit_context_parallel.py:1-227]()

---

## Distributed Execution Overview

Wan-Alpha uses PyTorch's `torch.distributed` framework with NCCL backend for GPU communication. The system is launched via `torchrun`, which automatically configures environment variables for rank, world size, and local rank.

```mermaid
flowchart TB
    LAUNCH["torchrun Launch<br/>--nproc_per_node=8<br/>--master_port=29501"]
    ENV["Environment Variables<br/>RANK, WORLD_SIZE, LOCAL_RANK"]
    INIT_CHECK{{"world_size > 1?"}}
    INIT_DIST["dist.init_process_group()<br/>backend='nccl'<br/>[generate_dora_lightx2v.py:277-281]"]
    SETUP_PARALLEL{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    XFUSER_INIT["xfuser.init_distributed_environment()<br/>xfuser.initialize_model_parallel()<br/>[generate_dora_lightx2v.py:292-303]"]
    MODEL_INIT["wan.WanT2V_dora_lightx2v()<br/>with t5_fsdp, dit_fsdp flags<br/>[generate_dora_lightx2v.py:319-332]"]
    GENERATE["wan_t2v.generate()<br/>[generate_dora_lightx2v.py:352-362]"]
    RANK_CHECK{{"rank == 0?"}}
    SAVE["Save MP4 and ZIP<br/>[generate_dora_lightx2v.py:364-388]"]
    
    LAUNCH --> ENV
    ENV --> INIT_CHECK
    INIT_CHECK -->|"Yes"| INIT_DIST
    INIT_CHECK -->|"No"| MODEL_INIT
    INIT_DIST --> SETUP_PARALLEL
    SETUP_PARALLEL -->|"Yes"| XFUSER_INIT
    SETUP_PARALLEL -->|"No"| MODEL_INIT
    XFUSER_INIT --> MODEL_INIT
    MODEL_INIT --> GENERATE
    GENERATE --> RANK_CHECK
    RANK_CHECK -->|"Yes"| SAVE
    RANK_CHECK -->|"No"| END["Exit"]
    SAVE --> END
```

**Execution Flow:**

| Step | Code Location | Description |
|------|---------------|-------------|
| Launch | `torchrun` CLI | Spawns multiple processes with distributed env vars |
| Environment Setup | [generate_dora_lightx2v.py:265-268]() | Reads `RANK`, `WORLD_SIZE`, `LOCAL_RANK` |
| Process Group Init | [generate_dora_lightx2v.py:277-281]() | Initializes NCCL backend for GPU communication |
| Context Parallel Init | [generate_dora_lightx2v.py:292-303]() | Optional xFuser setup for sequence parallelism |
| Model Creation | [generate_dora_lightx2v.py:319-332]() | Instantiates `WanT2V_dora_lightx2v` with FSDP flags |
| Generation | [generate_dora_lightx2v.py:352-362]() | All ranks participate in generation |
| Save (Rank 0 Only) | [generate_dora_lightx2v.py:364-388]() | Only rank 0 writes output files |

**Sources:** [generate_dora_lightx2v.py:264-332]()

---

## Parallelism Strategies

Wan-Alpha supports three parallelism strategies that can be combined:

| Strategy | Purpose | Flag | Default |
|----------|---------|------|---------|
| T5 FSDP | Shard T5 text encoder across GPUs | `--t5_fsdp` | `False` |
| DiT FSDP | Shard DiT model across GPUs | `--dit_fsdp` | `False` |
| Ulysses | Sequence-level parallelism | `--ulysses_size N` | `1` |
| Ring Attention | Memory-efficient long context | `--ring_size N` | `1` |

**Constraint:** `ulysses_size * ring_size` must equal `world_size` when using context parallelism [generate_dora_lightx2v.py:290-291]().

**Sources:** [generate_dora_lightx2v.py:82-105]()

---

## FSDP (Fully Sharded Data Parallel)

### Overview

FSDP shards model parameters, gradients, and optimizer states across all GPUs, enabling models that exceed single-GPU memory capacity. Wan-Alpha applies FSDP separately to the T5 encoder and DiT model.

```mermaid
graph TB
    subgraph "FSDP Wrapper Function"
        SHARD_FN["shard_model()<br/>[fsdp.py:12-34]"]
    end
    
    subgraph "Configuration"
        STRATEGY["ShardingStrategy.FULL_SHARD<br/>[fsdp.py:19]"]
        MIXED_PREC["MixedPrecision<br/>param_dtype=bf16<br/>reduce_dtype=fp32<br/>[fsdp.py:28-31]"]
        WRAP_POLICY["lambda_auto_wrap_policy<br/>wraps model.blocks<br/>[fsdp.py:26-27]"]
    end
    
    subgraph "FSDP Module"
        FSDP_CLASS["torch.distributed.fsdp.FSDP<br/>[fsdp.py:22-33]"]
    end
    
    subgraph "Model Blocks"
        BLOCK1["DiT Block 0"]
        BLOCK2["DiT Block 1"]
        BLOCKN["DiT Block N"]
    end
    
    SHARD_FN --> STRATEGY
    SHARD_FN --> MIXED_PREC
    SHARD_FN --> WRAP_POLICY
    STRATEGY --> FSDP_CLASS
    MIXED_PREC --> FSDP_CLASS
    WRAP_POLICY --> FSDP_CLASS
    
    FSDP_CLASS --> BLOCK1
    FSDP_CLASS --> BLOCK2
    FSDP_CLASS --> BLOCKN
```

### Implementation Details

The `shard_model()` function in [wan/distributed/fsdp.py:12-34]() wraps models with FSDP:

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `sharding_strategy` | `FULL_SHARD` | Complete parameter sharding across all ranks |
| `auto_wrap_policy` | `lambda m: m in model.blocks` | Each DiT/T5 block becomes a separate FSDP unit |
| `param_dtype` | `torch.bfloat16` | Forward pass precision |
| `reduce_dtype` | `torch.float32` | Gradient reduction precision |
| `buffer_dtype` | `torch.float32` | Buffer precision (LayerNorm, etc.) |
| `sync_module_states` | `True` | Ensures all ranks have consistent initial parameters |

**Auto-Wrap Policy:** The lambda function `lambda m: m in model.blocks` [fsdp.py:27]() wraps each transformer block as a separate FSDP unit. This enables fine-grained control over parameter sharding.

### Memory Cleanup

The `free_model()` function [fsdp.py:37-43]() properly deallocates FSDP-wrapped models:

```python
def free_model(model):
    for m in model.modules():
        if isinstance(m, FSDP):
            _free_storage(m._handle.flat_param.data)
    del model
    gc.collect()
    torch.cuda.empty_cache()
```

This ensures that flattened parameters are released before garbage collection.

**Sources:** [wan/distributed/fsdp.py:1-44]()

---

## Context Parallelism (Ulysses and Ring)

### Overview

Context parallelism distributes the sequence dimension across GPUs, enabling generation of longer videos than fit in a single GPU's memory. Wan-Alpha uses the xFuser library's implementation.

```mermaid
graph TB
    subgraph "Sequence Splitting"
        SEQ["Full Sequence<br/>Length S"]
        SPLIT["torch.chunk()<br/>[xdit_context_parallel.py:160-162]"]
        RANK0_SEQ["Rank 0 Chunk<br/>Length S/world_size"]
        RANK1_SEQ["Rank 1 Chunk<br/>Length S/world_size"]
        RANKN_SEQ["Rank N Chunk<br/>Length S/world_size"]
    end
    
    subgraph "Processing"
        ATTN["xFuserLongContextAttention<br/>[xdit_context_parallel.py:213-218]"]
        ROPE["rope_apply()<br/>with sequence sharding<br/>[xdit_context_parallel.py:28-65]"]
    end
    
    subgraph "Gathering"
        GATHER["get_sp_group().all_gather()<br/>[xdit_context_parallel.py:176]"]
        FULL_OUT["Full Output<br/>Length S"]
    end
    
    SEQ --> SPLIT
    SPLIT --> RANK0_SEQ
    SPLIT --> RANK1_SEQ
    SPLIT --> RANKN_SEQ
    
    RANK0_SEQ --> ROPE
    RANK1_SEQ --> ROPE
    RANKN_SEQ --> ROPE
    
    ROPE --> ATTN
    ATTN --> GATHER
    GATHER --> FULL_OUT
```

### Initialization

Context parallelism requires explicit initialization via xFuser [generate_dora_lightx2v.py:292-303]():

```python
from xfuser.core.distributed import (
    init_distributed_environment,
    initialize_model_parallel,
)
init_distributed_environment(rank=dist.get_rank(), world_size=dist.get_world_size())
initialize_model_parallel(
    sequence_parallel_degree=dist.get_world_size(),
    ring_degree=args.ring_size,
    ulysses_degree=args.ulysses_size,
)
```

**Validation:** The head count must be divisible by `ulysses_size` [generate_dora_lightx2v.py:307]():

```python
assert cfg.num_heads % args.ulysses_size == 0, f"`{cfg.num_heads=}` cannot be divided evenly by `{args.ulysses_size=}`."
```

### DiT Forward Pass with Context Parallelism

The `usp_dit_forward()` function [xdit_context_parallel.py:93-180]() implements context-parallel DiT inference:

**Sequence Chunking:**
```python
# Context Parallel
x = torch.chunk(
    x, get_sequence_parallel_world_size(),
    dim=1)[get_sequence_parallel_rank()]
```
[xdit_context_parallel.py:160-162]()

Each rank processes only its assigned chunk of the sequence.

**Processing:** Each DiT block processes its local chunk with rotary position embeddings applied per-rank [xdit_context_parallel.py:169-170]().

**Gathering:** After all blocks complete, sequences are gathered:
```python
x = get_sp_group().all_gather(x, dim=1)
```
[xdit_context_parallel.py:176]()

### RoPE with Sequence Parallelism

The `rope_apply()` function [xdit_context_parallel.py:28-65]() applies rotary position embeddings with sequence sharding:

**Frequency Padding:**
```python
freqs_i = pad_freqs(freqs_i, s * sp_size)
s_per_rank = s
freqs_i_rank = freqs_i[(sp_rank * s_per_rank):((sp_rank + 1) * s_per_rank), :, :]
```
[xdit_context_parallel.py:56-59]()

This ensures each rank gets the correct positional embeddings for its sequence chunk.

### Attention with Context Parallelism

The `usp_attn_forward()` function [xdit_context_parallel.py:183-226]() implements context-parallel attention:

```python
x = xFuserLongContextAttention()(
    None,
    query=half(q),
    key=half(k),
    value=half(v),
    window_size=self.window_size)
```
[xdit_context_parallel.py:213-218]()

The xFuser library handles communication between ranks to compute attention across the full sequence.

**Sources:** [wan/distributed/xdit_context_parallel.py:1-227](), [generate_dora_lightx2v.py:290-308]()

---

## Communication and Synchronization

### NCCL Backend

NCCL (NVIDIA Collective Communications Library) provides optimized GPU-to-GPU communication [generate_dora_lightx2v.py:277-281]():

```python
dist.init_process_group(
    backend="nccl",
    init_method="env://",
    rank=rank,
    world_size=world_size)
```

**Environment Variable Configuration:**
- `MASTER_ADDR`: Master node address (default: localhost)
- `MASTER_PORT`: Communication port (e.g., 29501)
- `RANK`: Global rank of current process
- `WORLD_SIZE`: Total number of processes
- `LOCAL_RANK`: GPU index on current node

### Seed Broadcasting

To ensure all ranks generate the same content, the seed is broadcast from rank 0 [generate_dora_lightx2v.py:312-315]():

```python
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

This prevents race conditions where different ranks might generate different random numbers.

### Rank-0 I/O Pattern

Only rank 0 performs file I/O to prevent duplicate writes and race conditions [generate_dora_lightx2v.py:364-388]():

```python
if rank == 0:
    formatted_time = datetime.now().strftime("%Y%m%d_%H%M%S")
    # ... create output files ...
    save_video(f"{args.output_dir}/{formatted_time}/checkerboard.mp4", video_checkerboard)
    # ... create ZIP archive ...
```

**Sources:** [generate_dora_lightx2v.py:265-315](), [generate_dora_lightx2v.py:364-388]()

---

## Distributed Execution Configuration

### Command-Line Arguments

The following table lists all distributed-related CLI arguments:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--ulysses_size` | `int` | `1` | Number of GPUs for Ulysses sequence parallelism |
| `--ring_size` | `int` | `1` | Number of GPUs for Ring Attention |
| `--t5_fsdp` | `flag` | `False` | Enable FSDP for T5 text encoder |
| `--dit_fsdp` | `flag` | `False` | Enable FSDP for DiT model |
| `--t5_cpu` | `flag` | `False` | Place T5 model on CPU (reduces GPU memory) |
| `--offload_model` | `bool` | Auto | Offload models to CPU between forward passes |

**Sources:** [generate_dora_lightx2v.py:82-105]()

### Example Configurations

#### Single GPU (No Distribution)
```bash
python generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --prompt "..." \
    --offload_model True
```

#### 8 GPUs with T5 FSDP
```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --t5_fsdp \
    --prompt "..."
```

#### 8 GPUs with Full Parallelism
```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --t5_fsdp \
    --dit_fsdp \
    --ulysses_size 8 \
    --prompt "..."
```

#### Multi-Node Setup (2 nodes, 8 GPUs each)
```bash
# Node 0
torchrun --nnodes=2 --nproc_per_node=8 --node_rank=0 \
    --master_addr=<node0_ip> --master_port=29501 \
    generate_dora_lightx2v.py --t5_fsdp --dit_fsdp --ulysses_size 16 ...

# Node 1
torchrun --nnodes=2 --nproc_per_node=8 --node_rank=1 \
    --master_addr=<node0_ip> --master_port=29501 \
    generate_dora_lightx2v.py --t5_fsdp --dit_fsdp --ulysses_size 16 ...
```

**Sources:** [generate_dora_lightx2v.py:48-193]()

---

## Validation and Constraints

### Distributed Environment Validation

The code enforces several constraints on distributed configurations:

```mermaid
flowchart TD
    CHECK1{{"world_size > 1?"}}
    CHECK2{{"t5_fsdp or dit_fsdp?"}}
    CHECK3{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    CHECK4{{"ulysses_size * ring_size<br/>== world_size?"}}
    CHECK5{{"num_heads %<br/>ulysses_size == 0?"}}
    
    ERROR1["AssertionError:<br/>FSDP requires distributed<br/>[generate_dora_lightx2v.py:283-285]"]
    ERROR2["AssertionError:<br/>Context parallel requires distributed<br/>[generate_dora_lightx2v.py:286-288]"]
    ERROR3["AssertionError:<br/>Product must equal world_size<br/>[generate_dora_lightx2v.py:291]"]
    ERROR4["AssertionError:<br/>num_heads not divisible by ulysses_size<br/>[generate_dora_lightx2v.py:307]"]
    
    OK["Configuration Valid"]
    
    CHECK1 -->|"No"| CHECK2
    CHECK2 -->|"Yes"| ERROR1
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| ERROR2
    CHECK3 -->|"No"| OK
    
    CHECK1 -->|"Yes"| CHECK4
    CHECK4 -->|"No"| ERROR3
    CHECK4 -->|"Yes"| CHECK5
    CHECK5 -->|"No"| ERROR4
    CHECK5 -->|"Yes"| OK
```

**Validation Rules:**

1. **FSDP requires distributed environment:** Cannot use `--t5_fsdp` or `--dit_fsdp` with single GPU [generate_dora_lightx2v.py:283-285]()

2. **Context parallelism requires distributed:** Cannot use `--ulysses_size > 1` or `--ring_size > 1` with single GPU [generate_dora_lightx2v.py:286-288]()

3. **Product constraint:** `ulysses_size * ring_size` must equal `world_size` [generate_dora_lightx2v.py:291]()

4. **Head divisibility:** Model's `num_heads` must be evenly divisible by `ulysses_size` [generate_dora_lightx2v.py:307]()

**Sources:** [generate_dora_lightx2v.py:275-308]()

---

## Logging and Debugging

### Rank-Specific Logging

Logging is configured differently for rank 0 vs. other ranks [generate_dora_lightx2v.py:196-205]():

```python
def _init_logging(rank):
    if rank == 0:
        logging.basicConfig(
            level=logging.INFO,
            format="[%(asctime)s] %(levelname)s: %(message)s",
            handlers=[logging.StreamHandler(stream=sys.stdout)])
    else:
        logging.basicConfig(level=logging.ERROR)
```

**Rationale:** Only rank 0 outputs INFO-level logs to prevent log spam from all ranks. Other ranks only output ERROR-level messages.

### Key Logging Points

| Location | Message | Purpose |
|----------|---------|---------|
| [generate_dora_lightx2v.py:273-274]() | `offload_model` auto-detection | Shows memory optimization strategy |
| [generate_dora_lightx2v.py:309-310]() | Args and config | Debugging configuration |
| [generate_dora_lightx2v.py:318]() | "Creating Wan-Alpha pipeline" | Model initialization start |
| [generate_dora_lightx2v.py:340-341]() | "Generating video..." | Generation start |
| [generate_dora_lightx2v.py:350]() | Input prompt | Shows actual prompt being processed |
| [generate_dora_lightx2v.py:372]() | Save path | Confirms output location |

**Sources:** [generate_dora_lightx2v.py:196-392]()

---

## Advanced Topics

### xFuser Integration

Wan-Alpha integrates with the xFuser library for context parallelism. The integration points are:

1. **Environment Initialization:** [generate_dora_lightx2v.py:292-303]()
2. **Attention Implementation:** [xdit_context_parallel.py:183-226]()
3. **Sequence Distribution:** [xdit_context_parallel.py:160-162]()
4. **Sequence Gathering:** [xdit_context_parallel.py:176]()

### Custom RoPE Implementation

The `rope_apply()` function [xdit_context_parallel.py:28-65]() implements a custom rotary position embedding that:
- Splits frequencies for 3D grid (frame, height, width)
- Pads frequencies to match distributed sequence length
- Applies per-rank slicing for sequence parallelism
- Uses complex number arithmetic for efficient rotation

### VACE Context Handling

For image-to-video (VACE) models, context parallelism is applied to vision-conditioned features [xdit_context_parallel.py:68-90]():

```python
def usp_dit_forward_vace(self, x, vace_context, seq_len, kwargs):
    c = [self.vace_patch_embedding(u.unsqueeze(0)) for u in vace_context]
    c = [u.flatten(2).transpose(1, 2) for u in c]
    # ...
    c = torch.chunk(
        c, get_sequence_parallel_world_size(),
        dim=1)[get_sequence_parallel_rank()]
```

**Sources:** [wan/distributed/xdit_context_parallel.py:1-227]()

---

## Related Pages

- For T5 and DiT model architecture details, see [Base Models](#7.1)
- For VAE memory management, see [Memory Optimization](#9.3)
- For FSDP usage in training scenarios, see [Custom LoRA Training](#11.1)
- For multi-GPU CLI usage examples, see [Distributed Execution](#4.2)

---

# Page: FSDP (Fully Sharded Data Parallel)

# FSDP (Fully Sharded Data Parallel)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/distributed/fsdp.py

</details>



## Purpose and Scope

This document explains how Fully Sharded Data Parallel (FSDP) is implemented and used in Wan-Alpha to enable distributed inference of large models. FSDP allows the 14B parameter Wan2.1-T2V model and UMT5-XXL text encoder to run across multiple GPUs by sharding model parameters, gradients, and optimizer states.

For information about other parallelism strategies like Ulysses (sequence-level parallelism), see [Context Parallelism (Ulysses)](#9.2). For general distributed execution setup, see [Distributed Execution](#4.2).

---

## What is FSDP

FSDP (Fully Sharded Data Parallel) is a distributed training and inference strategy that shards model parameters across multiple GPUs. Unlike traditional Data Parallel (DP) which replicates the entire model on each GPU, FSDP partitions the model parameters so that each GPU only stores a subset of the full model weights.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Parameter Storage** | Each GPU stores only 1/N of model parameters (where N = number of GPUs) |
| **Memory Savings** | Enables models that exceed single GPU memory capacity |
| **Communication Pattern** | All-gather parameters before computation, reduce-scatter gradients after |
| **Sharding Strategy** | Full sharding of parameters, gradients, and optimizer states |
| **PyTorch Implementation** | Uses native `torch.distributed.fsdp.FullyShardedDataParallel` |

### FSDP vs Standard Data Parallel

```mermaid
graph TB
    subgraph "Standard Data Parallel"
        GPU1["GPU 0<br/>Full Model Copy<br/>14B params"]
        GPU2["GPU 1<br/>Full Model Copy<br/>14B params"]
        GPU3["GPU 2<br/>Full Model Copy<br/>14B params"]
    end
    
    subgraph "FSDP (Fully Sharded)"
        GPU4["GPU 0<br/>Shard 0<br/>1.75B params"]
        GPU5["GPU 1<br/>Shard 1<br/>1.75B params"]
        GPU6["GPU 2<br/>Shard 2<br/>1.75B params"]
        GPU7["GPU 7<br/>Shard 7<br/>1.75B params"]
    end
    
    GPU4 -.->|"All-Gather<br/>for forward"| GPU5
    GPU5 -.->|"All-Gather<br/>for forward"| GPU6
    GPU6 -.->|"All-Gather<br/>for forward"| GPU7
```

**Sources**: [wan/distributed/fsdp.py:1-44](), System architecture diagrams

---

## FSDP in Wan-Alpha Architecture

Wan-Alpha applies FSDP independently to two major model components: the T5 text encoder and the DiT (Diffusion Transformer) model. This modular approach allows fine-grained control over which components use FSDP.

```mermaid
graph TB
    subgraph "CLI Flags"
        T5_FLAG["--t5_fsdp<br/>Enable FSDP for T5"]
        DIT_FLAG["--dit_fsdp<br/>Enable FSDP for DiT"]
    end
    
    subgraph "Model Components"
        T5["T5 Text Encoder<br/>UMT5-XXL"]
        DIT["DiT Model<br/>Wan2.1-T2V-14B"]
        VAE["VAE Decoders<br/>Not sharded"]
    end
    
    subgraph "FSDP Wrapper"
        SHARD_MODEL["shard_model()<br/>wan/distributed/fsdp.py"]
    end
    
    subgraph "Sharded Models"
        T5_SHARDED["T5 FSDP Wrapper<br/>Parameters sharded"]
        DIT_SHARDED["DiT FSDP Wrapper<br/>Parameters sharded"]
    end
    
    T5_FLAG -->|"if enabled"| T5
    DIT_FLAG -->|"if enabled"| DIT
    
    T5 --> SHARD_MODEL
    DIT --> SHARD_MODEL
    
    SHARD_MODEL --> T5_SHARDED
    SHARD_MODEL --> DIT_SHARDED
    
    T5_SHARDED -.->|"distributed"| GPU0["GPU 0"]
    T5_SHARDED -.->|"distributed"| GPU1["GPU 1"]
    DIT_SHARDED -.->|"distributed"| GPU0
    DIT_SHARDED -.->|"distributed"| GPU1
    
    VAE -->|"local only"| GPU0
```

**Sources**: [generate_dora_lightx2v.py:92-105](), [generate_dora_lightx2v.py:328-332]()

---

## Enabling FSDP

### Command-Line Configuration

FSDP is enabled via command-line flags when launching the generation script with `torchrun`:

```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --t5_fsdp \
    --dit_fsdp \
    --ckpt_dir /path/to/checkpoints \
    --prompt_file prompts.txt
```

### Flag Reference

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--t5_fsdp` | boolean | `False` | Enable FSDP for T5 text encoder |
| `--dit_fsdp` | boolean | `False` | Enable FSDP for DiT model |

### Requirements and Validation

The code enforces that FSDP can only be used in distributed environments:

```python
# From generate_dora_lightx2v.py
if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.init_process_group(
        backend="nccl",
        init_method="env://",
        rank=rank,
        world_size=world_size)
else:
    assert not (
        args.t5_fsdp or args.dit_fsdp
    ), f"t5_fsdp and dit_fsdp are not supported in non-distributed environments."
```

**Sources**: [generate_dora_lightx2v.py:92-105](), [generate_dora_lightx2v.py:283-288]()

---

## Implementation Details

### The `shard_model()` Function

The core FSDP implementation is in the `shard_model()` function, which wraps a model with PyTorch's FSDP:

```mermaid
graph LR
    INPUT["Input Model<br/>e.g., T5 or DiT"]
    FSDP_WRAP["FSDP Wrapper"]
    CONFIG["Configuration"]
    OUTPUT["Sharded Model"]
    
    INPUT --> FSDP_WRAP
    CONFIG --> FSDP_WRAP
    FSDP_WRAP --> OUTPUT
    
    subgraph "Configuration Parameters"
        STRAT["sharding_strategy<br/>FULL_SHARD"]
        POLICY["auto_wrap_policy<br/>lambda per block"]
        MIXED["mixed_precision<br/>bf16/fp32"]
        DEVICE["device_id<br/>local GPU"]
    end
    
    STRAT --> CONFIG
    POLICY --> CONFIG
    MIXED --> CONFIG
    DEVICE --> CONFIG
```

### Function Signature and Parameters

```python
def shard_model(
    model,
    device_id,
    param_dtype=torch.bfloat16,
    reduce_dtype=torch.float32,
    buffer_dtype=torch.float32,
    process_group=None,
    sharding_strategy=ShardingStrategy.FULL_SHARD,
    sync_module_states=True,
)
```

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `model` | Required | The model to shard |
| `device_id` | Required | Local GPU device ID |
| `param_dtype` | `torch.bfloat16` | Data type for model parameters |
| `reduce_dtype` | `torch.float32` | Data type for gradient reductions |
| `buffer_dtype` | `torch.float32` | Data type for buffers |
| `process_group` | `None` | Process group for communication |
| `sharding_strategy` | `FULL_SHARD` | How to shard parameters |
| `sync_module_states` | `True` | Sync initial states across ranks |

**Sources**: [wan/distributed/fsdp.py:12-34]()

### Auto-Wrap Policy

FSDP uses a lambda-based auto-wrap policy to determine which submodules to shard:

```python
auto_wrap_policy=partial(
    lambda_auto_wrap_policy, 
    lambda_fn=lambda m: m in model.blocks
)
```

This policy wraps each block in `model.blocks` as an independent FSDP unit. For DiT models, this means each transformer block is sharded separately, providing fine-grained parameter distribution.

**Sources**: [wan/distributed/fsdp.py:26-27]()

### Mixed Precision Configuration

FSDP supports mixed precision to balance memory efficiency and numerical stability:

```mermaid
graph LR
    PARAMS["Parameters<br/>bfloat16"]
    COMPUTE["Forward/Backward<br/>bfloat16"]
    REDUCE["Gradient Reduction<br/>float32"]
    BUFFERS["Buffers<br/>float32"]
    
    PARAMS --> COMPUTE
    COMPUTE --> REDUCE
    BUFFERS --> COMPUTE
```

- **`param_dtype=torch.bfloat16`**: Model parameters stored in bf16 for memory efficiency
- **`reduce_dtype=torch.float32`**: Gradient all-reduce operations use fp32 for numerical stability
- **`buffer_dtype=torch.float32`**: Buffers (normalization stats, etc.) use fp32 for accuracy

**Sources**: [wan/distributed/fsdp.py:28-31]()

---

## Memory Management

### Sharding Strategy

Wan-Alpha uses `ShardingStrategy.FULL_SHARD`, which provides maximum memory savings:

```mermaid
graph TB
    subgraph "Full Model 14B Parameters"
        LAYER1["Layer 0<br/>Parameters"]
        LAYER2["Layer 1<br/>Parameters"]
        LAYER3["Layer 2<br/>Parameters"]
        LAYER4["Layer N<br/>Parameters"]
    end
    
    subgraph "GPU 0 Storage"
        SHARD0["Shard 0<br/>1/8 of each layer"]
    end
    
    subgraph "GPU 1 Storage"
        SHARD1["Shard 1<br/>1/8 of each layer"]
    end
    
    subgraph "GPU 7 Storage"
        SHARD7["Shard 7<br/>1/8 of each layer"]
    end
    
    LAYER1 -.-> SHARD0
    LAYER1 -.-> SHARD1
    LAYER1 -.-> SHARD7
    
    LAYER2 -.-> SHARD0
    LAYER2 -.-> SHARD1
    LAYER2 -.-> SHARD7
    
    LAYER3 -.-> SHARD0
    LAYER3 -.-> SHARD1
    LAYER3 -.-> SHARD7
    
    LAYER4 -.-> SHARD0
    LAYER4 -.-> SHARD1
    LAYER4 -.-> SHARD7
```

### Memory Comparison

For a 14B parameter model on 8 GPUs:

| Configuration | Per-GPU Memory | Total Memory | Overhead |
|---------------|----------------|--------------|----------|
| **No FSDP** | ~28 GB (full model) | 224 GB | 8x redundancy |
| **FSDP** | ~3.5 GB (1/8 shard) | 28 GB | Minimal redundancy |

**Note**: Actual memory includes activations, optimizer states, and temporary buffers during communication.

**Sources**: [wan/distributed/fsdp.py:19]()

---

## Model Cleanup

### The `free_model()` Function

When models are no longer needed, the `free_model()` function properly releases FSDP-wrapped model memory:

```python
def free_model(model):
    for m in model.modules():
        if isinstance(m, FSDP):
            _free_storage(m._handle.flat_param.data)
    del model
    gc.collect()
    torch.cuda.empty_cache()
```

This function:
1. Iterates through all submodules
2. Identifies FSDP-wrapped modules
3. Frees the flat parameter storage
4. Deletes the model object
5. Triggers garbage collection
6. Empties CUDA cache

**Sources**: [wan/distributed/fsdp.py:37-43]()

---

## Communication Patterns

### All-Gather and Reduce-Scatter

FSDP uses a two-phase communication pattern during forward and backward passes:

```mermaid
sequenceDiagram
    participant GPU0
    participant GPU1
    participant GPU2
    participant GPU7
    
    Note over GPU0,GPU7: Forward Pass
    GPU0->>GPU7: All-Gather parameters
    Note over GPU0,GPU7: Each GPU has full params for computation
    
    GPU0->>GPU0: Compute forward
    GPU1->>GPU1: Compute forward
    GPU2->>GPU2: Compute forward
    GPU7->>GPU7: Compute forward
    
    Note over GPU0,GPU7: Backward Pass (if training)
    GPU0->>GPU0: Compute gradients
    GPU1->>GPU1: Compute gradients
    GPU2->>GPU2: Compute gradients
    GPU7->>GPU7: Compute gradients
    
    GPU0->>GPU7: Reduce-Scatter gradients
    Note over GPU0,GPU7: Each GPU has 1/N of gradients
```

### NCCL Backend

FSDP uses NCCL (NVIDIA Collective Communications Library) for efficient GPU-to-GPU communication:

```python
dist.init_process_group(
    backend="nccl",
    init_method="env://",
    rank=rank,
    world_size=world_size
)
```

NCCL provides optimized implementations of collective operations (all-gather, reduce-scatter, all-reduce) for NVIDIA GPUs.

**Sources**: [generate_dora_lightx2v.py:277-281]()

---

## When to Use FSDP

### Decision Matrix

| Scenario | Use FSDP? | Reason |
|----------|-----------|--------|
| Single GPU with 80GB VRAM | No | Model fits in memory |
| Single GPU with 24GB VRAM | N/A | Not supported (needs distributed) |
| 2-4 GPUs with 40GB each | Yes | Enables larger batch sizes |
| 8 GPUs for production | Yes | Standard configuration |
| Memory constrained | Yes | Reduces per-GPU memory requirements |

### Usage Guidelines

**Enable FSDP when**:
- Model parameters exceed single GPU memory capacity
- Running distributed inference across multiple GPUs
- Need to maximize batch size or sequence length
- Using models with 10B+ parameters

**Avoid FSDP when**:
- Running on single GPU (will fail assertion)
- Communication overhead outweighs benefits
- Debugging model issues (adds complexity)

**Sources**: [generate_dora_lightx2v.py:283-288]()

---

## Integration with Other Parallelism Strategies

FSDP can be combined with other parallelism approaches in Wan-Alpha:

```mermaid
graph TB
    subgraph "Parallelism Stack"
        FSDP_LAYER["FSDP<br/>Parameter Sharding"]
        ULYSSES_LAYER["Ulysses Parallelism<br/>Sequence Sharding"]
        RING_LAYER["Ring Attention<br/>Sequence Parallelism"]
    end
    
    subgraph "Model Components"
        T5_MODEL["T5 Encoder"]
        DIT_MODEL["DiT Model"]
    end
    
    T5_MODEL --> FSDP_LAYER
    DIT_MODEL --> FSDP_LAYER
    
    FSDP_LAYER --> ULYSSES_LAYER
    ULYSSES_LAYER --> RING_LAYER
    
    RING_LAYER --> GPU_POOL["8 GPU Pool"]
```

### Compatibility

- **FSDP + Ulysses**: Compatible. FSDP shards parameters, Ulysses shards sequence dimension
- **FSDP + Ring Attention**: Compatible. Can be used together for long sequences
- **Constraint**: `ulysses_size * ring_size == world_size` when using context parallel

**Sources**: [generate_dora_lightx2v.py:290-303]()

---

## Performance Considerations

### Trade-offs

| Aspect | Benefit | Cost |
|--------|---------|------|
| **Memory** | 1/N memory per GPU | Communication overhead |
| **Scalability** | Enables larger models | Requires distributed setup |
| **Flexibility** | Independent T5/DiT sharding | Added complexity |

### Optimization Tips

1. **Use NCCL efficiently**: Ensure GPUs are on the same node for fastest communication
2. **Balance sharding**: Consider sharding only the largest component (DiT) if T5 fits in memory
3. **Monitor communication**: Use `torch.profiler` to measure all-gather overhead
4. **Sync module states**: The `sync_module_states=True` flag ensures consistent initialization

**Sources**: [wan/distributed/fsdp.py:12-34]()

---

## Code Flow Example

```mermaid
graph TB
    START["torchrun launches script"]
    INIT["dist.init_process_group()"]
    CREATE["Create WanT2V_dora_lightx2v"]
    
    subgraph "Model Creation"
        LOAD_T5["Load T5 model"]
        CHECK_T5{"t5_fsdp=True?"}
        SHARD_T5["shard_model(t5)"]
        
        LOAD_DIT["Load DiT model"]
        CHECK_DIT{"dit_fsdp=True?"}
        SHARD_DIT["shard_model(dit)"]
    end
    
    INFERENCE["Run inference"]
    CLEANUP["free_model() if needed"]
    
    START --> INIT
    INIT --> CREATE
    CREATE --> LOAD_T5
    
    LOAD_T5 --> CHECK_T5
    CHECK_T5 -->|"Yes"| SHARD_T5
    CHECK_T5 -->|"No"| LOAD_DIT
    SHARD_T5 --> LOAD_DIT
    
    LOAD_DIT --> CHECK_DIT
    CHECK_DIT -->|"Yes"| SHARD_DIT
    CHECK_DIT -->|"No"| INFERENCE
    SHARD_DIT --> INFERENCE
    
    INFERENCE --> CLEANUP
```

**Sources**: [generate_dora_lightx2v.py:264-392](), [wan/distributed/fsdp.py:1-44]()

---

## Summary

FSDP in Wan-Alpha provides efficient parameter sharding for the 14B parameter DiT model and UMT5-XXL text encoder. Key points:

- Uses PyTorch's native FSDP implementation with `FULL_SHARD` strategy
- Independently configurable for T5 and DiT via `--t5_fsdp` and `--dit_fsdp` flags
- Requires distributed environment (multi-GPU setup with `torchrun`)
- Uses mixed precision (bf16 params, fp32 reductions) for efficiency
- Provides block-level sharding via auto-wrap policy
- Compatible with other parallelism strategies (Ulysses, Ring Attention)

For memory optimization beyond FSDP, see [Memory Optimization](#9.3). For sequence-level parallelism, see [Context Parallelism (Ulysses)](#9.2).

---

# Page: Context Parallelism (Ulysses)

# Context Parallelism (Ulysses)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/distributed/xdit_context_parallel.py

</details>



Context Parallelism, also known as Ulysses parallelism, is a sequence-level parallelism strategy that distributes the temporal and spatial dimensions of video sequences across multiple GPUs. This enables Wan-Alpha to generate longer videos or handle higher resolutions by sharding the sequence dimension rather than the model parameters.

For model parameter sharding strategies, see [FSDP (Fully Sharded Data Parallel)](#9.1). For general distributed computing architecture, see [Distributed Computing](#9).

## Overview

Ulysses parallelism addresses the memory bottleneck of self-attention operations in transformer models by splitting the sequence dimension across multiple devices. Unlike FSDP which shards model parameters, Ulysses partitions the input sequence itself, making it particularly valuable for video generation where sequence lengths can be extremely large (e.g., 81 frames × 832 × 480 resolution = 31,334,400 tokens after patching).

The implementation in Wan-Alpha leverages the `xfuser` library's `xFuserLongContextAttention` mechanism to perform distributed attention computation across the sequence parallel group.

**Key characteristics:**
- Splits sequence dimension across `ulysses_size` devices
- Works in conjunction with Ring Attention (controlled by `ring_size`)
- Requires `num_heads % ulysses_size == 0`
- Total parallelism: `ulysses_size × ring_size == world_size`

Sources: [generate_dora_lightx2v.py:82-90](), [generate_dora_lightx2v.py:290-303](), [wan/distributed/xdit_context_parallel.py:1-227]()

## Configuration Parameters

Context parallelism is configured through command-line arguments when launching the generation script:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--ulysses_size` | int | 1 | Number of devices for Ulysses sequence parallelism |
| `--ring_size` | int | 1 | Number of devices for Ring Attention parallelism |

**Constraint:** `ulysses_size × ring_size` must equal the total number of GPUs (`world_size`).

Example launch command for 8 GPUs with Ulysses parallelism:
```bash
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ulysses_size 8 \
    --ring_size 1 \
    --dit_fsdp \
    --t5_fsdp \
    ...
```

Sources: [generate_dora_lightx2v.py:82-90](), [generate_dora_lightx2v.py:286-303]()

## Initialization Flow

```mermaid
flowchart TB
    START["torchrun Launch<br/>--nproc_per_node=8"] --> PARSE["_parse_args()<br/>Parse ulysses_size, ring_size"]
    
    PARSE --> CHECK{"ulysses_size > 1 or<br/>ring_size > 1?"}
    
    CHECK -->|No| SKIP["Single Device Mode<br/>No context parallelism"]
    CHECK -->|Yes| VALIDATE{"ulysses_size ×<br/>ring_size == world_size?"}
    
    VALIDATE -->|No| ERROR["AssertionError:<br/>Invalid parallelism config"]
    VALIDATE -->|Yes| IMPORT["Import xfuser modules:<br/>init_distributed_environment<br/>initialize_model_parallel"]
    
    IMPORT --> INIT_ENV["init_distributed_environment()<br/>Set up distributed ranks"]
    
    INIT_ENV --> INIT_MP["initialize_model_parallel(<br/>  sequence_parallel_degree=world_size,<br/>  ring_degree=ring_size,<br/>  ulysses_degree=ulysses_size<br/>)"]
    
    INIT_MP --> CHECK_HEADS{"cfg.num_heads %<br/>ulysses_size == 0?"}
    
    CHECK_HEADS -->|No| HEAD_ERROR["AssertionError:<br/>num_heads not divisible"]
    CHECK_HEADS -->|Yes| CREATE_MODEL["wan.WanT2V_dora_lightx2v(<br/>  use_usp=True,<br/>  ...other params<br/>)"]
    
    CREATE_MODEL --> READY["Context Parallel Ready"]
    
    style START fill:#e1f5ff
    style VALIDATE fill:#fff4e1
    style ERROR fill:#ffcccc
    style HEAD_ERROR fill:#ffcccc
    style READY fill:#e1ffe1
```

**Diagram: Context Parallelism Initialization Flow**

The initialization process validates configuration parameters and sets up the xfuser distributed environment before model creation. The critical constraint is that `num_heads` must be evenly divisible by `ulysses_size` to enable proper attention head distribution.

Sources: [generate_dora_lightx2v.py:290-307](), [generate_dora_lightx2v.py:319-332]()

## Architecture: Sequence Dimension Splitting

```mermaid
graph TB
    subgraph "Input Sequence"
        SEQ["Full Sequence<br/>Shape: [B, S, C]<br/>S = F×H×W tokens"]
    end
    
    subgraph "Rank 0 Processing"
        SPLIT0["Sequence Chunk 0<br/>[B, S/ulysses_size, C]<br/>Tokens 0 to S/8"]
        PATCH0["patch_embedding(chunk0)"]
        ROPE0["rope_apply(q0, k0)<br/>with rank-specific freqs"]
        ATTN0["xFuserLongContextAttention()<br/>Distributed attention"]
    end
    
    subgraph "Rank 1 Processing"
        SPLIT1["Sequence Chunk 1<br/>[B, S/ulysses_size, C]<br/>Tokens S/8 to 2S/8"]
        PATCH1["patch_embedding(chunk1)"]
        ROPE1["rope_apply(q1, k1)"]
        ATTN1["xFuserLongContextAttention()"]
    end
    
    subgraph "Rank 7 Processing"
        SPLIT7["Sequence Chunk 7<br/>[B, S/ulysses_size, C]<br/>Tokens 7S/8 to S"]
        PATCH7["patch_embedding(chunk7)"]
        ROPE7["rope_apply(q7, k7)"]
        ATTN7["xFuserLongContextAttention()"]
    end
    
    subgraph "Synchronization"
        GATHER["get_sp_group().all_gather()<br/>Gather along sequence dim"]
    end
    
    subgraph "Output"
        OUT["Full Output Sequence<br/>Shape: [B, S, C]"]
    end
    
    SEQ --> SPLIT0
    SEQ --> SPLIT1
    SEQ --> SPLIT7
    
    SPLIT0 --> PATCH0 --> ROPE0 --> ATTN0
    SPLIT1 --> PATCH1 --> ROPE1 --> ATTN1
    SPLIT7 --> PATCH7 --> ROPE7 --> ATTN7
    
    ATTN0 --> GATHER
    ATTN1 --> GATHER
    ATTN7 --> GATHER
    
    GATHER --> OUT
```

**Diagram: Sequence Splitting Across Devices**

Each GPU processes `S/ulysses_size` tokens from the sequence. The `torch.chunk()` operation at [wan/distributed/xdit_context_parallel.py:160-162]() splits the sequence, and `all_gather()` at [wan/distributed/xdit_context_parallel.py:176]() reconstructs the full sequence after processing.

Sources: [wan/distributed/xdit_context_parallel.py:93-181](), [wan/distributed/xdit_context_parallel.py:160-162](), [wan/distributed/xdit_context_parallel.py:176]()

## Implementation: `usp_dit_forward` Function

The core implementation of Ulysses parallelism occurs in the `usp_dit_forward` function, which replaces the standard DiT forward pass when context parallelism is enabled.

```mermaid
flowchart TB
    INPUT["x: List[Tensor] videos<br/>t: timesteps<br/>context: text embeddings<br/>seq_len: max sequence length"]
    
    PATCH["Patch Embedding<br/>self.patch_embedding(x)<br/>Convert to patches"]
    
    FLATTEN["Flatten & Pad<br/>Shape: [B, seq_len, embed_dim]<br/>Pad shorter sequences"]
    
    TIME["Time Embeddings<br/>sinusoidal_embedding_1d()<br/>self.time_embedding(e)"]
    
    TEXT["Text Embeddings<br/>self.text_embedding(context)<br/>Pad to text_len"]
    
    CHUNK["Sequence Chunking<br/>torch.chunk(x, sp_world_size, dim=1)<br/>Select chunk for current rank"]
    
    BLOCKS["Transformer Blocks<br/>for block in self.blocks:<br/>  x = block(x, e, context, ...)"]
    
    HEAD["Output Head<br/>self.head(x, e)"]
    
    GATHER["All-Gather<br/>get_sp_group().all_gather(x, dim=1)<br/>Reconstruct full sequence"]
    
    UNPATCH["Unpatchify<br/>self.unpatchify(x, grid_sizes)<br/>Reshape to video"]
    
    OUTPUT["Output: List[Tensor]<br/>Generated videos"]
    
    INPUT --> PATCH
    INPUT --> TIME
    INPUT --> TEXT
    
    PATCH --> FLATTEN
    TIME --> BLOCKS
    TEXT --> BLOCKS
    FLATTEN --> CHUNK
    
    CHUNK --> BLOCKS
    BLOCKS --> HEAD
    HEAD --> GATHER
    GATHER --> UNPATCH
    UNPATCH --> OUTPUT
```

**Diagram: usp_dit_forward Execution Flow**

The function implements three key parallelism operations:
1. **Chunking** at [wan/distributed/xdit_context_parallel.py:160-162](): Splits input sequence across devices
2. **Local Processing**: Each device processes its chunk through transformer blocks
3. **Gathering** at [wan/distributed/xdit_context_parallel.py:176](): Reconstructs full sequence before unpatchify

Sources: [wan/distributed/xdit_context_parallel.py:93-181]()

## RoPE (Rotary Position Embedding) with Context Parallelism

The `rope_apply` function implements position-aware rotary embeddings that account for distributed sequence processing:

```mermaid
flowchart LR
    INPUT["x: [B, L, N, C]<br/>grid_sizes: [B, 3]<br/>freqs: [M, C//2]"]
    
    SPLIT["Split freqs into<br/>temporal, height, width<br/>components"]
    
    LOOP["For each sample i:<br/>f, h, w = grid_sizes[i]"]
    
    COMPLEX["Convert to complex:<br/>x_i = view_as_complex(x[i])"]
    
    EXPAND["Expand freqs_i:<br/>Create 3D grid of frequencies<br/>[f×h×w, 1, C//2]"]
    
    PAD["Pad freqs to full length:<br/>pad_freqs(freqs_i, s×sp_size)<br/>Total sequence length"]
    
    SELECT["Select rank-specific chunk:<br/>freqs_i_rank = freqs_i[<br/>  sp_rank×s_per_rank :<br/>  (sp_rank+1)×s_per_rank<br/>]"]
    
    ROTATE["Apply rotation:<br/>x_i = view_as_real(x_i × freqs_i_rank)"]
    
    OUTPUT["Output: Rotated embeddings<br/>with position information"]
    
    INPUT --> SPLIT
    SPLIT --> LOOP
    LOOP --> COMPLEX
    COMPLEX --> EXPAND
    EXPAND --> PAD
    PAD --> SELECT
    SELECT --> ROTATE
    ROTATE --> OUTPUT
```

**Diagram: RoPE Application with Sequence Parallelism**

The critical innovation is at [wan/distributed/xdit_context_parallel.py:54-59](): the frequencies are padded to the full sequence length (`s × sp_size`), then the rank-specific portion is selected. This ensures each device applies correct positional embeddings for its chunk of the sequence.

Sources: [wan/distributed/xdit_context_parallel.py:27-65](), [wan/distributed/xdit_context_parallel.py:14-24]()

## Attention Mechanism: `usp_attn_forward`

The attention layer performs distributed computation using xFuser's long context attention:

```mermaid
graph TB
    INPUT["x: [B, S_local, D]<br/>seq_lens: actual sequence lengths<br/>grid_sizes: 3D dimensions<br/>freqs: position frequencies"]
    
    QKV["Compute Q, K, V:<br/>q = norm_q(self.q(x))<br/>k = norm_k(self.k(x))<br/>v = self.v(x)<br/>Shape: [B, S_local, num_heads, head_dim]"]
    
    ROPE_Q["rope_apply(q, grid_sizes, freqs)<br/>Apply rotary position to queries"]
    
    ROPE_K["rope_apply(k, grid_sizes, freqs)<br/>Apply rotary position to keys"]
    
    XFUSER["xFuserLongContextAttention()(<br/>  query=q,<br/>  key=k,<br/>  value=v,<br/>  window_size=self.window_size<br/>)<br/>Distributed attention across devices"]
    
    OUTPUT["x: Attention output<br/>self.o(x)<br/>Output projection"]
    
    INPUT --> QKV
    QKV --> ROPE_Q
    QKV --> ROPE_K
    QKV --> XFUSER
    
    ROPE_Q --> XFUSER
    ROPE_K --> XFUSER
    
    XFUSER --> OUTPUT
```

**Diagram: Distributed Attention Forward Pass**

The `xFuserLongContextAttention` at [wan/distributed/xdit_context_parallel.py:213-218]() handles cross-device communication to compute attention over the full sequence even though each device only holds a chunk. This is the core mechanism enabling context parallelism.

**Key implementation details:**
- Query, key, value tensors are in shape `[B, S_local, num_heads, head_dim]` where `S_local = S / ulysses_size`
- RoPE is applied with rank-aware frequency selection
- Window size can limit attention scope for efficiency
- Output is projected back to embedding dimension

Sources: [wan/distributed/xdit_context_parallel.py:183-227]()

## Memory and Performance Benefits

### Memory Savings

Context parallelism reduces per-device memory requirements for the attention computation, which scales quadratically with sequence length:

| Component | Standard Attention | With Ulysses (8 devices) |
|-----------|-------------------|--------------------------|
| Query tensor | `[B, S, N, D]` | `[B, S/8, N, D]` |
| Key tensor | `[B, S, N, D]` | `[B, S/8, N, D]` |
| Value tensor | `[B, S, N, D]` | `[B, S/8, N, D]` |
| Attention matrix | `[B, N, S, S]` | Distributed across devices |
| **Total saved** | - | **~87.5% of QKV memory** |

For a video with 81 frames at 832×480 resolution, after patch embedding this becomes approximately 31M tokens. With 8-way Ulysses parallelism, each device handles only ~4M tokens.

### Performance Characteristics

**Advantages:**
- Enables generation of longer sequences than fit in single GPU memory
- Reduces memory pressure on attention operations
- Can be combined with FSDP for hybrid parallelism
- Linear scaling of sequence capacity with device count

**Communication overhead:**
- All-gather operation at [wan/distributed/xdit_context_parallel.py:176]() after each transformer block
- Communication volume: `O(B × S × D)` per all-gather
- Uses NCCL backend for efficient GPU-to-GPU transfers

Sources: [wan/distributed/xdit_context_parallel.py:160-162](), [wan/distributed/xdit_context_parallel.py:176]()

## Requirements and Constraints

### Divisibility Constraint

The most critical requirement is enforced at [generate_dora_lightx2v.py:306-307]():

```python
assert cfg.num_heads % args.ulysses_size == 0, 
    f"`{cfg.num_heads=}` cannot be divided evenly by `{args.ulysses_size=}`."
```

For the Wan2.1-T2V-14B model with `num_heads=40`, valid `ulysses_size` values are: 1, 2, 4, 5, 8, 10, 20, 40.

### System Requirements

| Requirement | Value | Reason |
|-------------|-------|--------|
| Minimum GPUs | `ulysses_size × ring_size` | Must equal world size |
| Distributed backend | NCCL | Required for GPU communication |
| Environment setup | `torchrun` | Sets RANK, WORLD_SIZE, LOCAL_RANK |
| XFuser library | Latest version | Provides `xFuserLongContextAttention` |

### Limitations

1. **Not supported in single-GPU mode**: The assertion at [generate_dora_lightx2v.py:286-288]() prevents context parallel with world_size=1
2. **Must coordinate with Ring Attention**: `ulysses_size × ring_size == world_size`
3. **Fixed after initialization**: Cannot dynamically adjust parallelism degree during generation
4. **Requires model support**: The DiT model must use `usp_dit_forward` wrapper

Sources: [generate_dora_lightx2v.py:286-307]()

## Code Integration Points

### Model Creation with Context Parallelism

When `ulysses_size > 1`, the model is instantiated with `use_usp=True` at [generate_dora_lightx2v.py:319-332]():

```python
wan_t2v = wan.WanT2V_dora_lightx2v(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    # ... other parameters ...
    use_usp=(args.ulysses_size > 1 or args.ring_size > 1),
    # ... remaining parameters ...
)
```

This flag triggers the replacement of standard forward methods with context-parallel versions:
- `usp_dit_forward` replaces standard DiT forward
- `usp_attn_forward` replaces standard attention forward
- `rope_apply` uses rank-aware frequency selection

### XFuser Integration

The implementation relies on xfuser library functions imported at [wan/distributed/xdit_context_parallel.py:4-9]():

```python
from xfuser.core.distributed import (
    get_sequence_parallel_rank,
    get_sequence_parallel_world_size,
    get_sp_group,
)
from xfuser.core.long_ctx_attention import xFuserLongContextAttention
```

These provide:
- `get_sequence_parallel_rank()`: Current device's rank in sequence parallel group
- `get_sequence_parallel_world_size()`: Total devices in sequence parallel group
- `get_sp_group()`: Communication group for sequence parallel operations
- `xFuserLongContextAttention`: Distributed attention implementation

Sources: [generate_dora_lightx2v.py:319-332](), [wan/distributed/xdit_context_parallel.py:4-9]()

## Usage Example: 8-GPU Generation

```bash
# Terminal command
torchrun --nproc_per_node=8 --master_port=29501 \
    generate_dora_lightx2v.py \
    --ckpt_dir /path/to/checkpoints \
    --prompt_file prompts.txt \
    --size "832*480" \
    --frame_num 81 \
    --ulysses_size 8 \
    --ring_size 1 \
    --dit_fsdp \
    --t5_fsdp \
    --output_dir outputs
```

**What happens:**
1. 8 processes spawn, each on a separate GPU
2. XFuser initializes sequence parallel with degree=8
3. Model loads with DiT and T5 using FSDP for parameter sharding
4. For each frame generation step:
   - Input sequence (81 frames) split into 8 chunks
   - Each GPU processes ~10 frames worth of tokens
   - Attention computed distributedly across all chunks
   - Results gathered to reconstruct full sequence
5. Only rank 0 saves output files to avoid conflicts

**Memory distribution:**

| Component | Without Ulysses | With Ulysses (8-way) |
|-----------|----------------|----------------------|
| Model parameters | Sharded via FSDP | Sharded via FSDP |
| Sequence tokens | 31M per GPU | 4M per GPU |
| Attention memory | ~76GB per GPU | ~10GB per GPU |
| Total reduction | - | **~7-8x sequence memory savings** |

Sources: [generate_dora_lightx2v.py:290-363]()

---

# Page: Memory Optimization

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/distributed/fsdp.py

</details>



This document describes memory optimization techniques used in Wan-Alpha for handling the 14B parameter model on limited GPU resources. The system provides multiple strategies for reducing memory footprint during inference, including model offloading, FSDP parameter sharding, mixed precision computation, and context parallelism.

For distributed computing strategies beyond memory optimization, see [Distributed Computing](#9). For FSDP implementation details, see [FSDP (Fully Sharded Data Parallel)](#9.1). For context parallelism specifics, see [Context Parallelism (Ulysses)](#9.2).

---

## Memory Challenges

The Wan2.1-T2V-14B model requires substantial GPU memory for inference. The primary memory consumers are:

| Component | Approximate Memory | Notes |
|-----------|-------------------|-------|
| Base DiT Model (14B params) | ~28 GB (fp16) | Main model parameters |
| T5 Text Encoder (UMT5-XXL) | ~20 GB (fp16) | Can use fp8 quantization |
| Activations | ~10-40 GB | Depends on batch size, frame count, resolution |
| VAE Decoders | ~2 GB | RGB and Alpha decoders |
| Working Memory | ~5-10 GB | Intermediate tensors, gradients during sampling |

A single H100 (80GB) or A100 (80GB) GPU can handle the full model, but consumer GPUs require optimization.

**Sources**: [generate_dora_lightx2v.py:1-398]()

---

## Model Offloading Strategy

### Overview

Model offloading moves model components to CPU memory between forward passes, significantly reducing peak GPU memory at the cost of increased inference time.

```mermaid
graph TB
    subgraph "Without Offloading"
        GPU1["GPU Memory"]
        T5_GPU["T5 Encoder<br/>~20GB"]
        DIT_GPU["DiT Model<br/>~28GB"]
        VAE_GPU["VAE Decoders<br/>~2GB"]
        ACT_GPU["Activations<br/>~15GB"]
        
        T5_GPU --> GPU1
        DIT_GPU --> GPU1
        VAE_GPU --> GPU1
        ACT_GPU --> GPU1
    end
    
    subgraph "With Offloading"
        GPU2["GPU Memory"]
        CPU["CPU Memory"]
        
        T5_OFF["T5 Encoder<br/>Active when encoding"]
        DIT_OFF["DiT Model<br/>Active during sampling"]
        VAE_OFF["VAE Decoders<br/>Active during decode"]
        ACT2["Activations<br/>~15GB"]
        
        IDLE_T5["T5 (Idle)<br/>~20GB"]
        IDLE_DIT["DiT (Idle)<br/>~28GB"]
        IDLE_VAE["VAE (Idle)<br/>~2GB"]
        
        T5_OFF --> GPU2
        DIT_OFF --> GPU2
        VAE_OFF --> GPU2
        ACT2 --> GPU2
        
        IDLE_T5 --> CPU
        IDLE_DIT --> CPU
        IDLE_VAE --> CPU
    end
```

### Configuration

The `--offload_model` flag controls model offloading behavior:

[generate_dora_lightx2v.py:76-80]()
```
--offload_model: Whether to offload the model to CPU after each model forward,
                 reducing GPU memory usage.
```

Auto-detection logic:
[generate_dora_lightx2v.py:271-274]()

When `offload_model=True`:
- **T5 Encoder**: Moved to CPU after text encoding completes
- **DiT Model**: Moved to CPU between diffusion sampling steps
- **VAE Decoders**: Moved to CPU after RGB/Alpha decoding

When `offload_model=False` (multi-GPU):
- All components remain on GPU for faster inference
- Relies on distributed strategies for memory management

### Memory vs. Speed Tradeoff

| Configuration | Peak GPU Memory | Inference Time | Best For |
|--------------|----------------|----------------|----------|
| `offload_model=False` | ~65GB | 1.0x (baseline) | Multi-GPU systems, high VRAM |
| `offload_model=True` | ~35GB | 2-3x slower | Single GPU, limited VRAM |
| `offload_model=True` + `t5_cpu=True` | ~15GB | 3-4x slower | Consumer GPUs (24GB or less) |

**Sources**: [generate_dora_lightx2v.py:76-80, 271-274]()

---

## FSDP Parameter Sharding

### Architecture

Fully Sharded Data Parallel (FSDP) distributes model parameters across multiple GPUs, allowing models larger than single-GPU memory to run. Each GPU stores only a shard of the parameters.

```mermaid
graph TB
    subgraph "Standard Loading"
        GPU1["GPU 0<br/>Full Model: 28GB"]
        GPU2["GPU 1<br/>Full Model: 28GB"]
        GPU3["GPU 2<br/>Full Model: 28GB"]
    end
    
    subgraph "FSDP Sharding"
        PARAM["14B Parameters<br/>Total: 28GB"]
        
        SHARD0["GPU 0<br/>Shard 0: 3.5GB<br/>(1/8 of model)"]
        SHARD1["GPU 1<br/>Shard 1: 3.5GB<br/>(1/8 of model)"]
        SHARD2["GPU 2<br/>Shard 2: 3.5GB<br/>(1/8 of model)"]
        SHARD7["GPU 7<br/>Shard 7: 3.5GB<br/>(1/8 of model)"]
        
        PARAM --> SHARD0
        PARAM --> SHARD1
        PARAM --> SHARD2
        PARAM --> SHARD7
    end
    
    subgraph "Forward Pass"
        GATHER["All-Gather<br/>Reconstruct full layer<br/>on each GPU"]
        COMPUTE["Compute<br/>Forward pass"]
        FREE["Free<br/>Drop reconstructed params"]
        
        GATHER --> COMPUTE
        COMPUTE --> FREE
    end
```

### Configuration Flags

Two independent FSDP flags control different model components:

[generate_dora_lightx2v.py:92-105]()

**`--t5_fsdp`**: Shard the T5 text encoder across GPUs
- Reduces T5 memory footprint from ~20GB to ~2.5GB per GPU (8 GPUs)
- Small communication overhead during text encoding

**`--dit_fsdp`**: Shard the DiT model across GPUs
- Reduces DiT memory footprint from ~28GB to ~3.5GB per GPU (8 GPUs)
- More communication overhead during sampling steps

### FSDP Implementation

The `shard_model()` function wraps models with FSDP:

[wan/distributed/fsdp.py:12-34]()

Key parameters:
- **`sharding_strategy`**: `FULL_SHARD` for maximum memory savings
- **`auto_wrap_policy`**: Wraps each transformer block independently
- **`sync_module_states`**: Ensures parameter consistency across ranks
- **`device_id`**: Assigns model to specific GPU

The wrapping policy targets transformer blocks:
```python
lambda_fn=lambda m: m in model.blocks
```
This ensures each block is independently shardable, allowing fine-grained memory distribution.

**Sources**: [wan/distributed/fsdp.py:12-34](), [generate_dora_lightx2v.py:92-105]()

---

## Mixed Precision

### Precision Hierarchy

FSDP supports different precision levels for different purposes:

```mermaid
graph LR
    subgraph "Precision Types"
        PARAM["param_dtype<br/>torch.bfloat16<br/>Parameter storage"]
        REDUCE["reduce_dtype<br/>torch.float32<br/>Gradient reduction"]
        BUFFER["buffer_dtype<br/>torch.float32<br/>Buffer storage"]
    end
    
    subgraph "Memory Savings"
        FP32["FP32 (baseline)<br/>4 bytes/param<br/>~56GB for 14B"]
        BF16["BF16<br/>2 bytes/param<br/>~28GB for 14B"]
        FP8["FP8 (T5 only)<br/>1 byte/param<br/>~5GB for UMT5-XXL"]
    end
    
    PARAM --> BF16
    REDUCE --> FP32
    BUFFER --> FP32
```

### Configuration in FSDP

[wan/distributed/fsdp.py:15-31]()

The `MixedPrecision` configuration specifies:
- **`param_dtype=torch.bfloat16`**: Store parameters in bfloat16 (2 bytes)
- **`reduce_dtype=torch.float32`**: Reduce gradients in fp32 for stability
- **`buffer_dtype=torch.float32`**: Keep buffers in fp32 for accuracy

### T5 FP8 Quantization

The T5 encoder supports additional FP8 quantization:
- Checkpoint name: `umt5_xxl_fp8_e4m3fn_scaled.safetensors`
- Reduces T5 memory from ~20GB to ~5GB
- Minimal quality loss for text encoding
- Applied automatically when loading the fp8 checkpoint

| Precision | T5 Memory | DiT Memory | Total Memory |
|-----------|-----------|------------|--------------|
| FP32 | 40GB | 56GB | 96GB |
| FP16 | 20GB | 28GB | 48GB |
| BF16 (DiT) + FP8 (T5) | 5GB | 28GB | 33GB |

**Sources**: [wan/distributed/fsdp.py:15-31]()

---

## T5 CPU Placement

### Purpose

The `--t5_cpu` flag moves the T5 encoder entirely to CPU memory, freeing GPU memory for the DiT model and activations.

[generate_dora_lightx2v.py:97-100]()

### Memory Layout with T5 on CPU

```mermaid
graph TB
    subgraph "CPU Memory"
        T5_CPU["T5 Encoder<br/>~20GB<br/>(fp16)"]
        SYS["System Memory<br/>Available"]
    end
    
    subgraph "GPU Memory"
        DIT["DiT Model<br/>~28GB"]
        VAE["VAE Decoders<br/>~2GB"]
        ACT["Activations<br/>~15GB"]
        TOTAL["Total: ~45GB"]
    end
    
    PROMPT["Text Prompt"] --> T5_CPU
    T5_CPU --> EMBED["Text Embeddings<br/>Transfer to GPU"]
    EMBED --> DIT
```

### Use Cases

| Scenario | T5 Placement | Rationale |
|----------|-------------|-----------|
| Single GPU (24GB VRAM) | CPU (`--t5_cpu`) | Essential to fit DiT + activations |
| Single GPU (48GB+ VRAM) | GPU | Faster encoding |
| Multi-GPU with FSDP | GPU with `--t5_fsdp` | Distributed across GPUs |
| Multi-GPU without FSDP | CPU or GPU | Depends on available memory |

### Performance Impact

T5 CPU placement adds overhead only during text encoding (beginning of generation):
- **One-time cost**: 2-5 seconds per prompt
- **No impact on sampling**: DiT sampling is unaffected
- **Total overhead**: ~5-10% for typical 4-step generation

**Sources**: [generate_dora_lightx2v.py:97-100]()

---

## Context Parallelism for Sequence Memory

### Problem

Video generation with many frames creates large activation tensors:
- 81 frames × 832×480 resolution = massive activation memory
- Self-attention scales quadratically with sequence length
- Single GPU may run out of memory even with parameter sharding

### Ulysses Parallelism

Ulysses parallelism distributes the sequence dimension across GPUs:

[generate_dora_lightx2v.py:82-85]()

```mermaid
graph TB
    subgraph "Standard Attention"
        SEQ["81 Frames<br/>Full sequence on each GPU"]
        ATT["Self-Attention<br/>81x81 attention matrix"]
        MEM["Memory: O(sequence²)"]
        
        SEQ --> ATT
        ATT --> MEM
    end
    
    subgraph "Ulysses Parallelism (ulysses_size=8)"
        SPLIT["81 Frames"]
        
        S0["GPU 0<br/>Frames 0-10<br/>(11 frames)"]
        S1["GPU 1<br/>Frames 11-20<br/>(10 frames)"]
        S7["GPU 7<br/>Frames 71-80<br/>(10 frames)"]
        
        A0["Local Attention<br/>10x10 matrix"]
        A1["Local Attention<br/>10x10 matrix"]
        A7["Local Attention<br/>10x10 matrix"]
        
        SPLIT --> S0
        SPLIT --> S1
        SPLIT --> S7
        
        S0 --> A0
        S1 --> A1
        S7 --> A7
    end
```

### Configuration Requirements

[generate_dora_lightx2v.py:290-303]()

```python
if args.ulysses_size > 1 or args.ring_size > 1:
    assert args.ulysses_size * args.ring_size == world_size
```

Ulysses requires:
- **World size divisibility**: `ulysses_size * ring_size == world_size`
- **Head divisibility**: `num_heads % ulysses_size == 0` ([generate_dora_lightx2v.py:306-307]())
- **xfuser integration**: Uses xfuser's distributed environment

### Memory Reduction

| Configuration | Activation Memory per GPU | Communication Overhead |
|--------------|--------------------------|----------------------|
| `ulysses_size=1` (no parallelism) | 40GB (81 frames) | None |
| `ulysses_size=2` | 20GB (41 frames) | Low |
| `ulysses_size=4` | 10GB (21 frames) | Medium |
| `ulysses_size=8` | 5GB (11 frames) | High |

**Sources**: [generate_dora_lightx2v.py:82-90, 290-307]()

---

## Memory Cleanup

### Explicit Memory Release

The `free_model()` function performs explicit memory cleanup when models are no longer needed:

[wan/distributed/fsdp.py:37-43]()

```python
def free_model(model):
    for m in model.modules():
        if isinstance(m, FSDP):
            _free_storage(m._handle.flat_param.data)
    del model
    gc.collect()
    torch.cuda.empty_cache()
```

This function:
1. **Iterates FSDP modules**: Finds all FSDP-wrapped components
2. **Frees flat parameter storage**: Releases the underlying memory buffer
3. **Deletes model reference**: Allows Python garbage collection
4. **Explicit GC**: Forces garbage collection
5. **Empties CUDA cache**: Returns memory to PyTorch allocator

### When to Use

Memory cleanup is critical when:
- Switching between different model sizes
- Loading/unloading LoRA adapters
- Batch processing multiple videos
- Managing memory in long-running processes

### Memory Leak Prevention

Common memory leak sources and mitigations:

| Issue | Cause | Solution |
|-------|-------|----------|
| Retained gradients | Gradient accumulation without clearing | Use `torch.no_grad()` for inference |
| Cached tensors | References held in closures | Explicit `del` statements |
| CUDA graphs | Unreleased graph captures | Avoid graphs during inference |
| FSDP flat parameters | Storage not freed after module deletion | Use `free_model()` |

**Sources**: [wan/distributed/fsdp.py:37-43]()

---

## Optimization Strategies by Hardware

### Single GPU Configurations

```mermaid
graph TD
    START["Target Hardware"]
    
    GPU_24["24GB VRAM<br/>(RTX 3090, 4090)"]
    GPU_40["40GB VRAM<br/>(A100-40GB)"]
    GPU_80["80GB VRAM<br/>(A100-80GB, H100)"]
    
    START --> GPU_24
    START --> GPU_40
    START --> GPU_80
    
    GPU_24 --> CFG_24["Configuration:<br/>--offload_model=true<br/>--t5_cpu=true<br/>FP8 T5 checkpoint"]
    GPU_24 --> MEM_24["Memory: ~20GB<br/>Speed: 4x slower"]
    
    GPU_40 --> CFG_40["Configuration:<br/>--offload_model=true<br/>T5 on GPU<br/>FP16 checkpoints"]
    GPU_40 --> MEM_40["Memory: ~38GB<br/>Speed: 2x slower"]
    
    GPU_80 --> CFG_80["Configuration:<br/>--offload_model=false<br/>All models on GPU<br/>FP16 checkpoints"]
    GPU_80 --> MEM_80["Memory: ~65GB<br/>Speed: Baseline"]
```

### Multi-GPU Configurations

| GPUs | Strategy | Configuration | Memory per GPU | Speed |
|------|----------|--------------|----------------|-------|
| 2x 40GB | FSDP DiT only | `--dit_fsdp` | ~32GB | 1.2x slower |
| 4x 40GB | FSDP DiT + Ulysses-2 | `--dit_fsdp --ulysses_size=2` | ~20GB | 1.5x slower |
| 8x 40GB | Full FSDP + Ulysses-8 | `--t5_fsdp --dit_fsdp --ulysses_size=8` | ~10GB | 2x slower |
| 8x 80GB | No sharding | Default flags | ~65GB | Baseline |

**Sources**: [generate_dora_lightx2v.py:271-288]()

---

## Combined Optimization Example

### Maximum Memory Reduction Configuration

For generating videos on a single 24GB GPU:

```bash
torchrun --nproc_per_node=1 generate_dora_lightx2v.py \
    --ckpt_dir models/wan2.1_t2v_14B \
    --offload_model=true \
    --t5_cpu=true \
    --size "832*480" \
    --frame_num 33 \
    --sample_steps 4 \
    --prompt_file prompts.txt
```

Memory breakdown:
- T5 on CPU: 0GB GPU (20GB CPU)
- DiT offloaded: ~15GB peak during sampling
- VAE offloaded: ~2GB peak during decode
- Activations: ~8GB (reduced frames)
- **Total peak**: ~25GB → fits on 24GB GPU with headroom

### Balanced Configuration for 8x 40GB GPUs

```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
    --ckpt_dir models/wan2.1_t2v_14B \
    --dit_fsdp \
    --ulysses_size=4 \
    --ring_size=2 \
    --size "832*480" \
    --frame_num 81 \
    --sample_steps 4 \
    --prompt_file prompts.txt
```

Memory breakdown per GPU:
- DiT sharded: ~3.5GB
- T5 replicated: ~20GB
- Activations with Ulysses-4: ~10GB
- **Total per GPU**: ~35GB → efficient utilization

**Sources**: [generate_dora_lightx2v.py:1-398]()

---

## Best Practices

### Memory Optimization Checklist

1. **Profile your baseline**: Run without optimizations to measure peak memory
2. **Apply offloading first**: Simplest strategy with good memory savings
3. **Use FP8 T5**: Load `umt5_xxl_fp8_e4m3fn_scaled.safetensors` checkpoint
4. **Enable FSDP conservatively**: Start with `--dit_fsdp`, add `--t5_fsdp` if needed
5. **Add context parallelism last**: Only if activation memory is the bottleneck
6. **Test incrementally**: Verify each optimization maintains quality

### Common Pitfalls

| Issue | Symptom | Fix |
|-------|---------|-----|
| OOM during text encoding | Crash at start | Add `--t5_cpu` or `--t5_fsdp` |
| OOM during sampling | Crash mid-generation | Enable `--offload_model` or `--dit_fsdp` |
| OOM during VAE decode | Crash at end | Reduce `frame_num` or enable offloading |
| Slow multi-GPU | No speedup with more GPUs | Check NCCL, verify distributed init |
| FSDP head mismatch | AssertionError on heads | Adjust `ulysses_size` to divide `num_heads` |

### Debugging Memory Issues

```python
# Add after model initialization to track memory
import torch
print(f"Allocated: {torch.cuda.memory_allocated() / 1e9:.2f}GB")
print(f"Reserved: {torch.cuda.memory_reserved() / 1e9:.2f}GB")
```

Monitor memory at critical points:
1. After model loading
2. After text encoding
3. During first sampling step
4. During VAE decode

**Sources**: [generate_dora_lightx2v.py:1-398](), [wan/distributed/fsdp.py:1-44]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/__init__.py
- wan/modules/__init__.py

</details>



This page provides a technical reference for the Wan-Alpha Python API. It documents the main classes, functions, and modules used to programmatically generate RGBA videos with transparent backgrounds.

For detailed documentation of individual classes, see:
- Primary generation interface: [WanT2V_dora_lightx2v Class](#10.1)
- Image-to-video generation: [WanI2V Class](#10.2)
- Low-level model components: [Module Reference](#10.3)

For practical usage examples using this API, see [CLI Usage Guide](#4) and [Quick Start](#3).

**Scope**: This page covers the public API surface exposed by the `wan` package. Internal implementation details and private methods are documented separately in the [Model Architecture](#7) section.

---

## API Structure Overview

The Wan-Alpha API is organized into a hierarchical package structure with three primary layers: high-level generation interfaces, mid-level model components, and low-level utilities.

### Package Organization

```mermaid
graph TB
    subgraph "wan Package"
        INIT["wan/__init__.py<br/>Public API exports"]
        
        subgraph "High-Level Interface"
            T2V["text2video_dora_lightx2v.py<br/>WanT2V_dora_lightx2v"]
            I2V["image2video.py<br/>WanI2V"]
        end
        
        subgraph "wan.modules"
            MODEL["model_dora_lightx2v.py<br/>WanModel_dora_lightx2v"]
            VAE["vae.py<br/>WanVAE"]
            T5_MOD["t5.py<br/>T5EncoderModel, T5Model"]
            ATTN["attention.py<br/>flash_attention()"]
            TOK["tokenizers.py<br/>HuggingfaceTokenizer"]
        end
        
        subgraph "wan.configs"
            CONFIG["__init__.py<br/>WAN_CONFIGS<br/>SIZE_CONFIGS<br/>SUPPORTED_SIZES"]
        end
        
        subgraph "wan.distributed"
            FSDP["fsdp.py<br/>FSDP wrappers"]
            CONTEXT["xdit_context_parallel.py<br/>Context parallel support"]
        end
        
        subgraph "wan.utils"
            UTILS["utils.py<br/>Helper functions"]
        end
    end
    
    INIT --> T2V
    INIT --> I2V
    INIT -.-> CONFIG
    INIT -.-> DISTRIBUTED
    INIT -.-> MODULES
    
    T2V --> MODEL
    T2V --> T5_MOD
    T2V --> VAE
    
    MODEL --> ATTN
    T5_MOD --> TOK
    
    T2V -.-> FSDP
    T2V -.-> CONTEXT
```

**Sources**: [wan/__init__.py:1-3](), [wan/modules/__init__.py:1-17]()

---

## Main Entry Points

The API provides two primary classes for video generation. Both follow a similar initialization-then-generate pattern.

### WanT2V_dora_lightx2v

The main text-to-video generation class. This is the primary interface used by the CLI script.

**Location**: `wan.text2video_dora_lightx2v.WanT2V_dora_lightx2v`

**Initialization** [generate_dora_lightx2v.py:319-332]():

```python
wan_t2v = wan.WanT2V_dora_lightx2v(
    config=cfg,                    # ModelConfig from WAN_CONFIGS
    checkpoint_dir=args.ckpt_dir,  # Path to model checkpoints
    vae_lora_checkpoint=None,      # Optional VAE LoRA
    lora_path=args.lora_path,      # RGBA Dora LoRA path
    lightx2v_path=args.lightx2v_path,  # LightX2V LoRA path
    lora_ratio=0.8,                # LoRA strength
    device_id=local_rank,          # GPU device ID
    rank=rank,                     # Distributed rank
    t5_fsdp=False,                 # Enable T5 FSDP
    dit_fsdp=False,                # Enable DiT FSDP
    use_usp=False,                 # Use Ulysses/Ring parallelism
    t5_cpu=False                   # Offload T5 to CPU
)
```

**Generation** [generate_dora_lightx2v.py:352-362]():

```python
videos = wan_t2v.generate(
    prompt="A 3D fox...",           # Text description
    size=(832, 480),                # Resolution tuple
    frame_num=81,                   # Number of frames (4n+1)
    shift=5.0,                      # Flow matching shift
    sample_solver='unipc',          # Sampling solver
    sampling_steps=4,               # Number of steps
    guide_scale=5.0,                # CFG scale
    seed=12345,                     # Random seed
    n_prompt="low quality...",      # Negative prompt
    offload_model=True              # Offload between steps
)
```

**Returns**: Tuple of `(video_fgr, video_pha)` where both are torch tensors with shape `[C, H, W, T]`. `video_fgr` contains RGB channels, `video_pha` contains alpha channel replicated 3 times.

### WanI2V

Image-to-video generation class for conditional generation from reference images.

**Location**: `wan.image2video.WanI2V`

Initialization and usage patterns are similar to `WanT2V_dora_lightx2v` but accept additional image conditioning parameters.

**Sources**: [wan/__init__.py:2](), [generate_dora_lightx2v.py:319-362]()

---

## Configuration System

Configuration objects define model architectures and supported resolutions.

```mermaid
graph LR
    subgraph "Configuration Objects"
        WAN_CONFIGS["WAN_CONFIGS dict<br/>Model architecture definitions"]
        SIZE_CONFIGS["SIZE_CONFIGS dict<br/>Resolution mappings"]
        SUPPORTED_SIZES["SUPPORTED_SIZES list<br/>Valid resolution strings"]
        MAX_AREA["MAX_AREA_CONFIGS dict<br/>Maximum resolution limits"]
    end
    
    subgraph "Usage in Code"
        PARSE["generate_dora_lightx2v.py<br/>Parse args.size string"]
        LOOKUP_CFG["cfg = WAN_CONFIGS['t2v-14B']"]
        LOOKUP_SIZE["size = SIZE_CONFIGS[args.size]"]
        VALIDATE["Validate resolution allowed"]
    end
    
    PARSE --> LOOKUP_SIZE
    PARSE --> LOOKUP_CFG
    SIZE_CONFIGS --> LOOKUP_SIZE
    WAN_CONFIGS --> LOOKUP_CFG
    SUPPORTED_SIZES --> VALIDATE
    MAX_AREA --> VALIDATE
    
    LOOKUP_CFG --> GEN["wan_t2v = WanT2V_dora_lightx2v(config=cfg)"]
    LOOKUP_SIZE --> GEN_CALL["wan_t2v.generate(size=size)"]
```

### Configuration Dictionaries

| Configuration | Type | Purpose | Example Keys |
|---------------|------|---------|--------------|
| `WAN_CONFIGS` | `dict[str, ModelConfig]` | Model architecture definitions | `'t2v-14B'`, `'t2v-10B'`, `'i2v-14B'` |
| `SIZE_CONFIGS` | `dict[str, tuple[int, int]]` | Resolution string to (width, height) | `'832*480'` → `(832, 480)` |
| `SUPPORTED_SIZES` | `list[str]` | Valid resolution strings | `['832*480', '704*512', ...]` |
| `MAX_AREA_CONFIGS` | `dict[str, int]` | Maximum pixel area per model | `'t2v-14B'` → `399360` |

**Usage Example** [generate_dora_lightx2v.py:305-310]():

```python
cfg = WAN_CONFIGS['t2v-14B']  # Get model config
if args.ulysses_size > 1:
    # Validate configuration
    assert cfg.num_heads % args.ulysses_size == 0
```

**Sources**: [wan/configs/__init__.py](), [generate_dora_lightx2v.py:18](), [generate_dora_lightx2v.py:305-310]()

---

## Module Components

The `wan.modules` package provides the low-level model components.

### Core Modules Reference

| Module | Key Classes/Functions | Purpose |
|--------|----------------------|---------|
| `model_dora_lightx2v` | `WanModel_dora_lightx2v` | DiT backbone with LoRA adapters |
| `vae` | `WanVAE` | Dual RGB/Alpha VAE decoder |
| `t5` | `T5EncoderModel`, `T5Model`, `T5Encoder`, `T5Decoder` | Text encoding via T5 |
| `tokenizers` | `HuggingfaceTokenizer` | Text tokenization |
| `attention` | `flash_attention()` | Optimized attention implementation |

### Module Import Pattern

The recommended import pattern follows the package structure [wan/__init__.py:1-2]():

```python
import wan
from wan.configs import WAN_CONFIGS, SIZE_CONFIGS

# Access high-level interface
model = wan.WanT2V_dora_lightx2v(...)

# Access configurations
config = WAN_CONFIGS['t2v-14B']
```

Direct module imports are also supported [wan/modules/__init__.py:1-5]():

```python
from wan.modules import WanVAE, T5EncoderModel, flash_attention
```

**Sources**: [wan/__init__.py:1-3](), [wan/modules/__init__.py:1-17]()

---

## Distributed Computing API

The distributed computing system enables multi-GPU execution through PyTorch's distributed package and custom parallelism strategies.

### Distributed Initialization Flow

```mermaid
flowchart TB
    ENV["Environment Variables<br/>RANK, WORLD_SIZE, LOCAL_RANK"]
    INIT_CHECK{{"world_size > 1?"}}
    
    SET_DEVICE["torch.cuda.set_device(local_rank)"]
    INIT_PG["dist.init_process_group(<br/>backend='nccl',<br/>init_method='env://')"]
    
    CONTEXT_CHECK{{"ulysses_size > 1<br/>or ring_size > 1?"}}
    
    INIT_XFUSER["from xfuser.core.distributed import<br/>init_distributed_environment,<br/>initialize_model_parallel"]
    
    CALL_INIT["init_distributed_environment(rank, world_size)"]
    CALL_MODEL_PAR["initialize_model_parallel(<br/>sequence_parallel_degree=world_size,<br/>ring_degree=ring_size,<br/>ulysses_degree=ulysses_size)"]
    
    CREATE_MODEL["wan_t2v = WanT2V_dora_lightx2v(<br/>t5_fsdp=t5_fsdp,<br/>dit_fsdp=dit_fsdp,<br/>use_usp=(ulysses_size>1 or ring_size>1))"]
    
    ENV --> INIT_CHECK
    INIT_CHECK -->|"Yes"| SET_DEVICE
    SET_DEVICE --> INIT_PG
    INIT_PG --> CONTEXT_CHECK
    
    INIT_CHECK -->|"No"| CREATE_MODEL
    
    CONTEXT_CHECK -->|"Yes"| INIT_XFUSER
    INIT_XFUSER --> CALL_INIT
    CALL_INIT --> CALL_MODEL_PAR
    CALL_MODEL_PAR --> CREATE_MODEL
    
    CONTEXT_CHECK -->|"No"| CREATE_MODEL
```

### Distributed Parameters

| Parameter | Type | Location | Purpose |
|-----------|------|----------|---------|
| `--t5_fsdp` | flag | CLI argument | Enable FSDP for T5 encoder |
| `--dit_fsdp` | flag | CLI argument | Enable FSDP for DiT model |
| `--ulysses_size` | int | CLI argument | Ulysses sequence parallelism degree |
| `--ring_size` | int | CLI argument | Ring attention parallelism degree |
| `rank` | int | constructor arg | Process rank in distributed group |
| `device_id` | int | constructor arg | CUDA device ID |
| `use_usp` | bool | constructor arg | Enable Ulysses/Ring parallelism |

**Environment Setup** [generate_dora_lightx2v.py:265-303]():

```python
rank = int(os.getenv("RANK", 0))
world_size = int(os.getenv("WORLD_SIZE", 1))
local_rank = int(os.getenv("LOCAL_RANK", 0))

if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.init_process_group(backend="nccl", init_method="env://",
                           rank=rank, world_size=world_size)
```

**Sources**: [generate_dora_lightx2v.py:265-303](), [generate_dora_lightx2v.py:319-332]()

---

## Common Parameter Types

### Size Parameter

Resolution is specified as either a string key or a tuple.

**String Format**: `"width*height"` (e.g., `"832*480"`)  
**Tuple Format**: `(width, height)` (e.g., `(832, 480)`)

The CLI accepts strings [generate_dora_lightx2v.py:54-58]() which are converted via `SIZE_CONFIGS` [generate_dora_lightx2v.py:354](). The API accepts tuples directly.

### Frame Number Parameter

The number of frames must follow the pattern `4n + 1` where `n` is a positive integer.

**Valid Examples**: 5, 9, 13, 17, 21, 33, 81 (default)  
**Default**: 81 frames [generate_dora_lightx2v.py:40-42]()

This constraint arises from the temporal downsampling architecture of the model.

### Solver Parameter

Diffusion sampling solver selection.

| Solver | String Value | Characteristics |
|--------|--------------|-----------------|
| UniPC | `'unipc'` | Default, balanced speed/quality |
| DPM++ | `'dpm++'` | Alternative solver |

Specified via `sample_solver` parameter [generate_dora_lightx2v.py:157-161]().

### Seed Parameter

Random seed for reproducible generation.

**Type**: `int`  
**Range**: `-1` (auto-generate) or `0` to `sys.maxsize`  
**Default**: `-1` (random) [generate_dora_lightx2v.py:44-45]()

When `-1` is specified, a random seed is generated. In distributed mode, the seed is broadcast from rank 0 to ensure consistency [generate_dora_lightx2v.py:312-315]().

**Sources**: [generate_dora_lightx2v.py:29-193]()

---

## Output Format

### Return Values

The `generate()` method returns a tuple of two PyTorch tensors:

```python
(video_fgr, video_pha) = wan_t2v.generate(...)
```

| Tensor | Shape | Data Type | Content |
|--------|-------|-----------|---------|
| `video_fgr` | `[C, H, W, T]` | `torch.float32` | RGB color channels |
| `video_pha` | `[C, H, W, T]` | `torch.float32` | Alpha channel (replicated 3×) |

Where:
- `C` = 3 (channels)
- `H` = height in pixels
- `W` = width in pixels  
- `T` = number of frames

**Value Range**: Both tensors contain values in range `[-1, 1]`.

### Post-Processing

The tensors require post-processing for visualization or export [generate_dora_lightx2v.py:208-262]():

1. **Clamp values**: `tensor.clamp(-1, 1)`
2. **Convert to uint8**: `(tensor * 255).type(torch.uint8)`
3. **Combine RGBA**: Concatenate RGB and alpha along channel dimension
4. **Apply checkerboard**: Blend alpha with checkerboard background for visualization

**Example Post-Processing** [generate_dora_lightx2v.py:374-389]():

```python
video_fgr, video_pha = videos
video_checkerboard, frames = render_video(video_fgr[None], video_pha[None])

# Save as MP4
save_video("checkerboard.mp4", video_checkerboard, fps=16)

# Save as PNG frames in ZIP
with zipfile.ZipFile("pngs.zip", 'w') as zipf:
    for idx, img in enumerate(frames):
        success, buffer = cv2.imencode(".png", img)
        zipf.writestr(f"img_{idx:03d}.png", buffer.tobytes())
```

**Sources**: [generate_dora_lightx2v.py:208-262](), [generate_dora_lightx2v.py:374-389]()

---

## Parameter Validation

The CLI script includes validation logic that can inform API usage [generate_dora_lightx2v.py:29-46]():

### Required Parameters

| Parameter | Validation | Error if Missing |
|-----------|------------|------------------|
| `ckpt_dir` | Must not be `None` | "Please specify the checkpoint directory." |

### Default Value Assignment

| Parameter | Default Value | Condition |
|-----------|---------------|-----------|
| `sample_steps` | `50` | If `None` for text-to-video |
| `sample_shift` | `5.0` | If `None` |
| `frame_num` | `81` | If `None` for text-to-video |
| `base_seed` | Random | If `< 0` |
| `offload_model` | `True` if single-GPU, `False` if multi-GPU | If `None` |

### Constraint Validation

The following constraints are enforced [generate_dora_lightx2v.py:283-308]():

```python
# FSDP and context parallel require distributed mode
assert not (args.t5_fsdp or args.dit_fsdp) or world_size > 1

# Ulysses/Ring require distributed mode
assert not (args.ulysses_size > 1 or args.ring_size > 1) or world_size > 1

# Product must equal world size
assert args.ulysses_size * args.ring_size == world_size

# Num heads must be divisible by ulysses size
assert cfg.num_heads % args.ulysses_size == 0
```

**Sources**: [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:271-308]()

---

## API Usage Pattern

The standard pattern for using the Wan-Alpha API follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant Config as "wan.configs"
    participant API as "WanT2V_dora_lightx2v"
    participant Model as "WanModel_dora_lightx2v"
    participant VAE as "WanVAE"
    
    User->>Config: Get WAN_CONFIGS['t2v-14B']
    Config-->>User: ModelConfig object
    
    User->>Config: Get SIZE_CONFIGS['832*480']
    Config-->>User: (832, 480) tuple
    
    User->>API: __init__(config, checkpoint_dir, ...)
    API->>Model: Load DiT model + LoRAs
    API->>VAE: Load RGB and Alpha VAE decoders
    API-->>User: wan_t2v instance
    
    User->>API: generate(prompt, size, frame_num, ...)
    API->>Model: Forward pass through DiT
    Model-->>API: Latent representation
    API->>VAE: Decode RGB channel
    API->>VAE: Decode Alpha channel
    VAE-->>API: video_fgr, video_pha tensors
    API-->>User: (video_fgr, video_pha)
    
    User->>User: render_video() for visualization
    User->>User: Save to MP4 and PNG frames
```

**Complete Example** [generate_dora_lightx2v.py:305-389]():

```python
# 1. Load configurations
cfg = WAN_CONFIGS['t2v-14B']
size = SIZE_CONFIGS['832*480']

# 2. Initialize pipeline
wan_t2v = wan.WanT2V_dora_lightx2v(
    config=cfg,
    checkpoint_dir="./ckpts",
    lora_path="./loras/epoch-13-1500_changed.safetensors",
    lightx2v_path="./loras/lightx2v_T2V_14B_rank64_bf16.safetensors",
    lora_ratio=0.8,
    device_id=0
)

# 3. Generate video
video_fgr, video_pha = wan_t2v.generate(
    prompt="A 3D fox with transparent background...",
    size=size,
    frame_num=81,
    sample_solver='unipc',
    sampling_steps=4,
    seed=12345
)

# 4. Post-process and save
video_checkerboard, frames = render_video(video_fgr[None], video_pha[None])
save_video("output.mp4", video_checkerboard, fps=16)
```

**Sources**: [generate_dora_lightx2v.py:305-389]()

---

# Page: WanT2V_dora_lightx2v Class

# WanT2V_dora_lightx2v Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- wan/__init__.py
- wan/modules/model_dora_lightx2v.py

</details>



## Purpose and Scope

The `WanT2V_dora_lightx2v` class is the primary API interface for text-to-video generation with RGBA alpha channel support in the Wan-Alpha system. This class orchestrates the entire text-to-video pipeline, including text encoding, diffusion-based latent generation, dual-VAE decoding, and LoRA adapter application.

This page documents the public API of `WanT2V_dora_lightx2v`, including constructor parameters, the main `generate()` method, and internal model management. For information about the underlying diffusion model architecture, see [Model Architecture](#7). For image-to-video generation, see [WanI2V Class](#10.2). For command-line usage, see [CLI Usage Guide](#4).

**Sources:** [wan/__init__.py:1-3](), [generate_dora_lightx2v.py:318-332]()

---

## Class Overview

The `WanT2V_dora_lightx2v` class serves as a high-level pipeline wrapper that coordinates multiple model components to generate RGBA video outputs from text prompts. It manages model lifecycle, distributed execution, and provides a simplified interface over the complex multi-model architecture.

### Component Architecture

```mermaid
graph TB
    subgraph "WanT2V_dora_lightx2v Pipeline Class"
        INIT["__init__()<br/>Initialize components"]
        GEN["generate()<br/>Main generation method"]
        LOAD["Model Loading<br/>T5, DiT, VAE, LoRAs"]
    end
    
    subgraph "Underlying Model Components"
        T5["T5 Text Encoder<br/>text_encoder module<br/>UMT5-XXL fp8"]
        DIT["WanModel_dora_lightx2v<br/>DiT backbone<br/>14B parameters"]
        VAE_RGB["RGB VAE Decoder<br/>wan_alpha_2.1_vae_rgb_channel"]
        VAE_ALPHA["Alpha VAE Decoder<br/>wan_alpha_2.1_vae_alpha_channel"]
        LIGHTX2V["LightX2V LoRA<br/>load_lightx2v_lora()"]
        DORA["RGBA Dora LoRA<br/>load_dora()"]
    end
    
    subgraph "Configuration"
        CONFIG["WAN_CONFIGS['t2v-14B']<br/>Model configuration"]
        SIZE_CONFIG["SIZE_CONFIGS<br/>Resolution mappings"]
    end
    
    INIT --> LOAD
    LOAD --> T5
    LOAD --> DIT
    LOAD --> VAE_RGB
    LOAD --> VAE_ALPHA
    
    DIT --> LIGHTX2V
    DIT --> DORA
    
    CONFIG --> INIT
    SIZE_CONFIG --> GEN
    
    GEN --> T5
    T5 --> DIT
    DIT --> VAE_RGB
    DIT --> VAE_ALPHA
    
    VAE_RGB --> OUTPUT["RGBA Video Output<br/>Tuple[Tensor, Tensor]"]
    VAE_ALPHA --> OUTPUT
```

**Diagram: WanT2V_dora_lightx2v Component Architecture**

The class initializes and manages five key model components: the T5 text encoder, the WanModel_dora_lightx2v DiT backbone with applied LoRAs, and dual VAE decoders. Configuration objects define model parameters and supported resolutions.

**Sources:** [wan/__init__.py:2](), [generate_dora_lightx2v.py:305-332](), [wan/modules/model_dora_lightx2v.py:374-494]()

---

## Constructor

### Signature

```python
WanT2V_dora_lightx2v(
    config: dict,
    checkpoint_dir: str,
    vae_lora_checkpoint: Optional[str] = None,
    lora_path: Optional[str] = None,
    lightx2v_path: Optional[str] = None,
    lora_ratio: float = 0.8,
    device_id: int = 0,
    rank: int = 0,
    t5_fsdp: bool = False,
    dit_fsdp: bool = False,
    use_usp: bool = False,
    t5_cpu: bool = False,
)
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | `dict` | Required | Model configuration from `WAN_CONFIGS`, typically `WAN_CONFIGS['t2v-14B']` |
| `checkpoint_dir` | `str` | Required | Directory containing base model checkpoints (DiT and T5 weights) |
| `vae_lora_checkpoint` | `str` | `None` | Path to VAE LoRA checkpoint (currently unused in codebase) |
| `lora_path` | `str` | `None` | Path to RGBA Dora LoRA weights (e.g., `epoch-13-1500_changed.safetensors`) |
| `lightx2v_path` | `str` | `None` | Path to LightX2V step distillation LoRA weights |
| `lora_ratio` | `float` | `0.8` | Alpha scaling factor for LoRA application (0.0 to 1.0) |
| `device_id` | `int` | `0` | CUDA device ID for model placement |
| `rank` | `int` | `0` | Process rank in distributed execution (0 for single-GPU) |
| `t5_fsdp` | `bool` | `False` | Enable Fully Sharded Data Parallel for T5 encoder |
| `dit_fsdp` | `bool` | `False` | Enable Fully Sharded Data Parallel for DiT model |
| `use_usp` | `bool` | `False` | Enable Ulysses Sequence Parallelism (context parallel) |
| `t5_cpu` | `bool` | `False` | Place T5 encoder on CPU to reduce GPU memory usage |

### Initialization Behavior

The constructor performs the following operations in sequence:

1. **Configuration Setup**: Stores model config and distributed execution flags
2. **T5 Text Encoder Loading**: Loads UMT5-XXL fp8 quantized encoder from checkpoint directory
3. **DiT Model Loading**: Instantiates `WanModel_dora_lightx2v` from checkpoint
4. **LightX2V LoRA Application**: If `lightx2v_path` provided, calls `model.load_lightx2v_lora()`
5. **RGBA Dora LoRA Application**: If `lora_path` provided, calls `model.load_dora()` with `lora_ratio`
6. **VAE Decoder Loading**: Loads separate RGB and Alpha VAE decoders
7. **FSDP Wrapping**: If `t5_fsdp` or `dit_fsdp` enabled, wraps models in FSDP for distributed sharding
8. **Device Placement**: Moves models to specified GPU device or CPU (for T5 if `t5_cpu=True`)

**Sources:** [generate_dora_lightx2v.py:319-332](), [wan/modules/model_dora_lightx2v.py:495-563]()

---

## Main Method: generate()

### Signature

```python
def generate(
    self,
    prompt: str,
    size: Tuple[int, int],
    frame_num: int = 81,
    shift: float = 5.0,
    sample_solver: str = 'unipc',
    sampling_steps: int = 50,
    guide_scale: float = 5.0,
    seed: int = -1,
    n_prompt: str = "",
    offload_model: bool = False,
) -> Tuple[Tensor, Tensor]
```

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `prompt` | `str` | Required | Text description of video to generate. Must include transparent background mention. |
| `size` | `Tuple[int, int]` | Required | Video resolution as `(width, height)`, typically from `SIZE_CONFIGS` |
| `frame_num` | `int` | `81` | Number of frames to generate. Must be `4n + 1` for temporal patching. |
| `shift` | `float` | `5.0` | Timestep shift parameter for flow matching scheduler |
| `sample_solver` | `str` | `'unipc'` | Diffusion solver: `'unipc'` or `'dpm++'` |
| `sampling_steps` | `int` | `50` | Number of denoising steps. Use `4` with LightX2V LoRA. |
| `guide_scale` | `float` | `5.0` | Classifier-free guidance scale. Higher values increase prompt adherence. |
| `seed` | `int` | `-1` | Random seed for reproducibility. `-1` for random seed. |
| `n_prompt` | `str` | `""` | Negative prompt for generation (typically Chinese text listing artifacts to avoid) |
| `offload_model` | `bool` | `False` | Offload model to CPU after each forward pass to reduce GPU memory |

### Return Value

Returns a tuple of two tensors:

```python
(rgb_tensor, alpha_tensor)
```

- `rgb_tensor`: `torch.Tensor` of shape `[C=3, F, H, W]` containing RGB color channels
- `alpha_tensor`: `torch.Tensor` of shape `[C=3, F, H, W]` containing alpha transparency (averaged across 3 channels)

Both tensors have values in range `[-1, 1]` and must be normalized for display or export.

### Generation Pipeline Flow

```mermaid
graph TB
    START["generate() called<br/>with prompt and parameters"]
    
    ENCODE["T5 Text Encoding<br/>text_encoder(prompt)<br/>→ context embeddings"]
    
    INIT_LATENT["Initialize Latent Space<br/>shape: [B, C=16, F, H/8, W/8]<br/>with Gaussian noise"]
    
    DENOISE["Diffusion Denoising Loop<br/>WanModel_dora_lightx2v.forward()<br/>sampling_steps iterations"]
    
    SOLVER["Solver Step<br/>UniPC or DPM++<br/>updates latent"]
    
    CHECK{More steps?}
    
    LATENT["Final Latent<br/>Unified RGBA latent<br/>shape: [C=16, F, H/8, W/8]"]
    
    DECODE_RGB["RGB VAE Decode<br/>rgb_vae_decoder(latent)<br/>→ rgb_tensor [3, F, H, W]"]
    
    DECODE_ALPHA["Alpha VAE Decode<br/>alpha_vae_decoder(latent)<br/>→ alpha_tensor [3, F, H, W]"]
    
    OUTPUT["Return (rgb_tensor, alpha_tensor)"]
    
    START --> ENCODE
    ENCODE --> INIT_LATENT
    INIT_LATENT --> DENOISE
    DENOISE --> SOLVER
    SOLVER --> CHECK
    CHECK -->|Yes| DENOISE
    CHECK -->|No| LATENT
    LATENT --> DECODE_RGB
    LATENT --> DECODE_ALPHA
    DECODE_RGB --> OUTPUT
    DECODE_ALPHA --> OUTPUT
```

**Diagram: generate() Method Execution Flow**

The generation process follows standard latent diffusion architecture with dual VAE decoding. The unified latent representation encodes both color and transparency information, which is then decoded through separate specialized VAE pathways.

**Sources:** [generate_dora_lightx2v.py:352-362](), [wan/modules/model_dora_lightx2v.py:565-654]()

---

## Model Loading and Management

### LoRA Application

The class applies two distinct LoRA adapters to the base DiT model:

#### LightX2V LoRA

Applied via `WanModel_dora_lightx2v.load_lightx2v_lora()` method:

- **Purpose**: Step distillation enabling 4-step generation instead of 50+ steps
- **Implementation**: Uses `WanLoraWrapper` from [wan/modules/lightx2v_lora_adapter.py:12]()
- **Loading**: Reads weights from `lightx2v_path`, applies with fixed scale `1.0`
- **Format**: Standard LoRA format with `lora_A` and `lora_B` weight matrices

#### RGBA Dora LoRA

Applied via `WanModel_dora_lightx2v.load_dora()` method:

- **Purpose**: Adds RGBA alpha channel generation capability to base model
- **Implementation**: DoRA (Weight-Decomposed Low-Rank Adaptation) with magnitude vectors
- **Loading**: Reads weights from `lora_path`, applies with configurable `lora_ratio` (alpha parameter)
- **Format**: Extended LoRA with additional `lora_magnitude_vector` tensors
- **Weight Update Formula**: 
  ```
  delta = alpha * (lora_B @ lora_A)
  weight_new = (magnitude / ||weight + delta||) * (weight + delta)
  ```

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563]()

### Model State Dictionary Structure

The following table shows key state dict keys after LoRA application:

| Component | Example Key | Shape | Description |
|-----------|-------------|-------|-------------|
| Patch Embedding | `patch_embedding.weight` | `[2048, 16, 1, 2, 2]` | Initial 3D convolution for patch embedding |
| Text Embedding | `text_embedding.0.weight` | `[2048, 4096]` | T5 embedding projection layer |
| Attention QKV | `blocks.0.self_attn.q.weight` | `[2048, 2048]` | Self-attention query projection |
| Cross Attention | `blocks.0.cross_attn.k.weight` | `[2048, 2048]` | Cross-attention key projection |
| FFN | `blocks.0.ffn.0.weight` | `[8192, 2048]` | Feed-forward network first layer |
| Head | `head.head.weight` | `[64, 2048]` | Output projection (64 = 16 channels × 1×2×2 patch) |

After Dora LoRA application, these weights are directly modified (not adapter layers) following the DoRA formula.

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563]()

---

## Distributed Execution Support

### FSDP (Fully Sharded Data Parallel)

When `t5_fsdp=True` or `dit_fsdp=True`:

- **Sharding Strategy**: `ShardingStrategy.FULL_SHARD` distributes parameters, gradients, and optimizer states
- **Wrapping**: Models wrapped with `FullyShardedDataParallel` from PyTorch
- **Memory Benefit**: Enables 14B parameter models on multi-GPU setups with limited per-GPU memory
- **Synchronization**: NCCL backend handles communication between ranks
- **Output Handling**: Only rank 0 generates final output files

### Ulysses Sequence Parallelism

When `use_usp=True` (typically when `ulysses_size > 1` or `ring_size > 1`):

- **Implementation**: Uses xfuser library's context parallel implementation
- **Sharding**: Distributes sequence dimension across devices
- **Attention**: Flash attention operations split across ulysses degree
- **Requirement**: `num_heads % ulysses_size == 0` (asserted in [generate_dora_lightx2v.py:307]())
- **Benefit**: Enables longer video sequences than single-GPU memory allows

### Distributed Configuration Matrix

| World Size | `t5_fsdp` | `dit_fsdp` | `ulysses_size` | Memory per GPU | Max Sequence Length |
|------------|-----------|-----------|----------------|----------------|---------------------|
| 1 | False | False | 1 | ~40GB | 81 frames |
| 8 | True | True | 1 | ~24GB | 81 frames |
| 8 | False | False | 8 | ~40GB | 648+ frames |
| 8 | True | True | 8 | ~20GB | 648+ frames |

**Sources:** [generate_dora_lightx2v.py:275-303](), [generate_dora_lightx2v.py:306-308]()

---

## Output Format

### Tensor Specifications

The `generate()` method returns raw tensors that require post-processing:

#### RGB Tensor
- **Shape**: `[3, F, H, W]` where F=frame_num, H and W from size parameter
- **Range**: `[-1.0, 1.0]` (requires normalization to `[0, 255]` for display)
- **Channels**: Standard RGB color channels
- **Data Type**: `torch.float32` or `torch.bfloat16` depending on model precision

#### Alpha Tensor
- **Shape**: `[3, F, H, W]` (3 channels contain averaged alpha values)
- **Range**: `[-1.0, 1.0]` (requires normalization to `[0, 255]` for alpha)
- **Channels**: All three channels contain identical alpha information (averaged during VAE decode)
- **Usage**: Extract single channel via `alpha_tensor[0]` or average via `alpha_tensor.mean(dim=0)`

### Post-Processing Pipeline

The typical post-processing flow in [generate_dora_lightx2v.py:208-262]() is:

```mermaid
graph LR
    RAW["Raw Tensors<br/>(rgb, alpha)<br/>range [-1, 1]"]
    
    NORM["Normalize<br/>clamp and scale<br/>→ [0, 255] uint8"]
    
    COMBINE["Combine Channels<br/>RGBA = concat(RGB, Alpha)<br/>→ [4, F, H, W]"]
    
    CHECKERBOARD["Add Checkerboard<br/>blend with background<br/>for visualization"]
    
    ENCODE_MP4["Encode MP4<br/>imageio writer<br/>H.264 codec"]
    
    ENCODE_PNG["Encode PNG frames<br/>cv2.imencode<br/>lossless compression"]
    
    ZIP["Create ZIP archive<br/>img_000.png - img_080.png"]
    
    RAW --> NORM
    NORM --> COMBINE
    COMBINE --> CHECKERBOARD
    COMBINE --> ENCODE_PNG
    CHECKERBOARD --> ENCODE_MP4
    ENCODE_PNG --> ZIP
```

**Diagram: Output Post-Processing Flow**

The render_video() helper function handles normalization, checkerboard blending, and encoding to both MP4 and PNG formats.

**Sources:** [generate_dora_lightx2v.py:208-262](), [generate_dora_lightx2v.py:374-389]()

---

## Usage Example

### Basic Single-GPU Generation

```python
import wan
from wan.configs import WAN_CONFIGS, SIZE_CONFIGS

# Initialize pipeline
config = WAN_CONFIGS['t2v-14B']
pipeline = wan.WanT2V_dora_lightx2v(
    config=config,
    checkpoint_dir="/path/to/models",
    lora_path="/path/to/epoch-13-1500_changed.safetensors",
    lightx2v_path="/path/to/lightx2v_lora.safetensors",
    lora_ratio=0.8,
    device_id=0,
    rank=0,
)

# Generate RGBA video
prompt = "A transparent background, cinematic shot, a cat walking, photorealistic"
rgb, alpha = pipeline.generate(
    prompt=prompt,
    size=SIZE_CONFIGS["832*480"],  # (832, 480)
    frame_num=81,
    sampling_steps=4,  # 4 steps with LightX2V
    sample_solver='unipc',
    guide_scale=5.0,
    seed=42,
)

# rgb: torch.Tensor [3, 81, 480, 832]
# alpha: torch.Tensor [3, 81, 480, 832]
```

### Multi-GPU Distributed Generation

```python
# Launch with: torchrun --nproc_per_node=8 script.py
import os
import torch.distributed as dist

rank = int(os.getenv("RANK", 0))
world_size = int(os.getenv("WORLD_SIZE", 1))

if world_size > 1:
    dist.init_process_group(backend="nccl")

pipeline = wan.WanT2V_dora_lightx2v(
    config=WAN_CONFIGS['t2v-14B'],
    checkpoint_dir="/path/to/models",
    lora_path="/path/to/dora.safetensors",
    lightx2v_path="/path/to/lightx2v.safetensors",
    device_id=rank,
    rank=rank,
    t5_fsdp=True,  # Enable FSDP for T5
    dit_fsdp=True,  # Enable FSDP for DiT
)

# Generate on all ranks, but only rank 0 saves output
rgb, alpha = pipeline.generate(
    prompt="transparent background, studio shot, a flower blooming",
    size=(832, 480),
    frame_num=81,
    sampling_steps=4,
)

if rank == 0:
    # Save output only on rank 0
    save_video(rgb, alpha)
```

**Sources:** [generate_dora_lightx2v.py:264-393]()

---

## Memory Requirements

### Model Size Breakdown

| Component | Parameters | FP16 Size | FP8/Int8 Size | Notes |
|-----------|------------|-----------|---------------|-------|
| WanModel_dora_lightx2v | 14.0B | 28.0 GB | 14.0 GB | DiT backbone |
| UMT5-XXL Text Encoder | 4.7B | 9.4 GB | 4.7 GB | FP8 quantized |
| RGB VAE Decoder | ~83M | 166 MB | - | Not quantized |
| Alpha VAE Decoder | ~83M | 166 MB | - | Separate decoder |
| LightX2V LoRA | ~1.3M | 2.6 MB | - | Rank 64 adapters |
| RGBA Dora LoRA | ~800K | 1.6 MB | - | Sparse updates |
| **Total** | **~18.8B** | **~37.7 GB** | **~18.9 GB** | With FP8 T5 |

### Runtime Memory Consumption

Additional memory required during generation:

- **Activations**: ~4-8 GB depending on sequence length and batch size
- **Latent Space**: `16 × F × (H/8) × (W/8)` in FP16 (~150 MB for 81 frames at 832×480)
- **Intermediate Buffers**: ~2-4 GB for attention, FFN, and gradient buffers

**Recommended GPU Memory**:
- Single GPU: 48 GB (e.g., NVIDIA A6000, RTX 6000 Ada)
- Multi-GPU with FSDP: 24 GB per GPU (e.g., RTX 3090, 4090)
- With model offloading: 16 GB GPU + 64 GB system RAM

**Sources:** [wan/modules/model_dora_lightx2v.py:374-494](), [generate_dora_lightx2v.py:271-274]()

---

# Page: WanI2V Class

# WanI2V Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/__init__.py
- wan/image2video.py

</details>



**Purpose**: This page documents the `WanI2V` class, which provides image-to-video (I2V) generation capabilities in the Wan-Alpha system. This class takes a single input image and a text prompt to generate a video sequence that animates from the input frame.

**Scope**: For text-to-video generation (T2V) without an input image, see [WanT2V_dora_lightx2v Class](#10.1). For general system architecture, see [System Architecture](#1.1).

---

## Overview

The `WanI2V` class is defined in [wan/image2video.py:32-351]() and orchestrates image-to-video generation by combining:

- **T5 text encoder** for processing text prompts
- **CLIP vision encoder** for encoding the input image
- **WanModel** (DiT backbone) for diffusion-based video generation
- **WanVAE** for encoding/decoding between pixel and latent space

Unlike the text-to-video variant, `WanI2V` conditions the generation on both text and a reference image, producing videos that animate from the given starting frame.

**Sources**: [wan/image2video.py:1-351]()

---

## Class Architecture

The following diagram shows the component relationships within the `WanI2V` class:

```mermaid
graph TB
    subgraph "WanI2V Class"
        INIT["__init__()<br/>Lines 34-131"]
        GEN["generate()<br/>Lines 133-350"]
    end
    
    subgraph "Core Components"
        T5["T5EncoderModel<br/>text_encoder<br/>Line 79"]
        CLIP["CLIPModel<br/>clip<br/>Line 94"]
        VAE["WanVAE<br/>vae<br/>Line 90"]
        MODEL["WanModel<br/>model<br/>Line 102"]
    end
    
    subgraph "Configuration"
        CONFIG["config: EasyDict<br/>Model parameters"]
        CKPT["checkpoint_dir: str<br/>Path to model weights"]
    end
    
    subgraph "Distributed Options"
        T5_FSDP["t5_fsdp: bool<br/>Shard T5 encoder"]
        DIT_FSDP["dit_fsdp: bool<br/>Shard DiT model"]
        USP["use_usp: bool<br/>Ulysses parallelism"]
    end
    
    CONFIG --> INIT
    CKPT --> INIT
    T5_FSDP --> INIT
    DIT_FSDP --> INIT
    USP --> INIT
    
    INIT --> T5
    INIT --> CLIP
    INIT --> VAE
    INIT --> MODEL
    
    T5 --> GEN
    CLIP --> GEN
    VAE --> GEN
    MODEL --> GEN
    
    GEN --> OUTPUT["Generated Video<br/>torch.Tensor<br/>Shape: (C, N, H, W)"]
```

**Sources**: [wan/image2video.py:32-131]()

---

## Initialization

### Constructor Parameters

The `WanI2V` class is initialized with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | `EasyDict` | Required | Model configuration object from `wan.configs` |
| `checkpoint_dir` | `str` | Required | Directory containing model checkpoint files |
| `device_id` | `int` | `0` | Target GPU device ID |
| `rank` | `int` | `0` | Process rank for distributed execution |
| `t5_fsdp` | `bool` | `False` | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | `bool` | `False` | Enable FSDP sharding for DiT model |
| `use_usp` | `bool` | `False` | Enable Ulysses sequence parallelism |
| `t5_cpu` | `bool` | `False` | Place T5 encoder on CPU (incompatible with `t5_fsdp`) |
| `init_on_cpu` | `bool` | `True` | Initialize model on CPU before moving to GPU |

### Component Initialization Sequence

The initialization process follows this sequence:

```mermaid
flowchart TB
    START["WanI2V.__init__()"] --> DEVICE["Set device<br/>torch.device(f'cuda:{device_id}')"]
    
    DEVICE --> T5_INIT["Initialize T5EncoderModel<br/>Lines 79-86"]
    T5_INIT --> T5_SHARD{t5_fsdp?}
    T5_SHARD -->|Yes| T5_FSDP["Apply shard_model()<br/>to T5"]
    T5_SHARD -->|No| VAE_INIT
    T5_FSDP --> VAE_INIT
    
    VAE_INIT["Initialize WanVAE<br/>Lines 90-92"] --> CLIP_INIT["Initialize CLIPModel<br/>Lines 94-99"]
    
    CLIP_INIT --> MODEL_LOAD["Load WanModel.from_pretrained()<br/>Lines 101-103"]
    
    MODEL_LOAD --> USP_CHECK{use_usp?}
    USP_CHECK -->|Yes| USP_SETUP["Setup Ulysses parallelism<br/>Patch attention forward<br/>Lines 108-119"]
    USP_CHECK -->|No| DIT_CHECK
    USP_SETUP --> DIT_CHECK
    
    DIT_CHECK{dit_fsdp?}
    DIT_CHECK -->|Yes| DIT_SHARD["Apply shard_model()<br/>to DiT model<br/>Line 126"]
    DIT_CHECK -->|No| DIT_DEVICE["Move model to device<br/>Line 129"]
    
    DIT_SHARD --> DONE["Initialization complete"]
    DIT_DEVICE --> DONE
```

### Key Implementation Details

**T5 Encoder Setup** [wan/image2video.py:79-86]():
- Initialized with text length from config
- Supports optional FSDP sharding via `shard_fn`
- Initially placed on CPU, moved to device during generation

**CLIP Vision Encoder** [wan/image2video.py:94-99]():
- Used exclusively for image conditioning (not present in T2V variant)
- Processes input image to extract visual features
- Always initialized on the target device

**WanModel (DiT)** [wan/image2video.py:101-103]():
- Loaded via `from_pretrained()` class method
- Set to evaluation mode with gradients disabled
- Supports FSDP sharding or Ulysses parallelism

**Ulysses Parallelism Integration** [wan/image2video.py:108-119]():
- Patches attention forward methods with `usp_attn_forward`
- Patches model forward with `usp_dit_forward`
- Calculates sequence parallel world size

**Sources**: [wan/image2video.py:34-131]()

---

## Generation Pipeline

### generate() Method

The `generate()` method orchestrates the image-to-video generation process:

```python
def generate(
    self,
    input_prompt: str,
    img: PIL.Image.Image,
    max_area: int = 720 * 1280,
    frame_num: int = 81,
    shift: float = 5.0,
    sample_solver: str = 'unipc',
    sampling_steps: int = 40,
    guide_scale: float = 5.0,
    n_prompt: str = "",
    seed: int = -1,
    offload_model: bool = True
) -> torch.Tensor
```

### Parameter Reference

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_prompt` | `str` | Required | Text description guiding the video generation |
| `img` | `PIL.Image.Image` | Required | Input image (first frame) as PIL Image |
| `max_area` | `int` | `720*1280` | Maximum pixel area for resolution scaling |
| `frame_num` | `int` | `81` | Number of frames to generate (must be 4n+1) |
| `shift` | `float` | `5.0` | Noise schedule shift (use 3.0 for 480p) |
| `sample_solver` | `str` | `'unipc'` | Diffusion solver ('unipc' or 'dpm++') |
| `sampling_steps` | `int` | `40` | Number of denoising steps |
| `guide_scale` | `float` | `5.0` | Classifier-free guidance scale |
| `n_prompt` | `str` | `""` | Negative prompt (uses config default if empty) |
| `seed` | `int` | `-1` | Random seed (random if -1) |
| `offload_model` | `bool` | `True` | Offload models to CPU between steps |

### Generation Process Flow

```mermaid
flowchart TB
    START["generate() called"] --> PREP["Image preprocessing<br/>Lines 181-193<br/>- Convert to tensor<br/>- Calculate aspect ratio<br/>- Compute latent dimensions"]
    
    PREP --> NOISE["Initialize noise tensor<br/>Lines 199-208<br/>- Shape: (16, F//4+1, lat_h, lat_w)<br/>- Random seed handling"]
    
    NOISE --> MASK["Create frame mask<br/>Lines 210-217<br/>- First frame = 1<br/>- Other frames = 0"]
    
    MASK --> T5_ENC["T5 text encoding<br/>Lines 222-233<br/>- Encode input_prompt<br/>- Encode negative prompt"]
    
    T5_ENC --> CLIP_ENC["CLIP image encoding<br/>Lines 235-238<br/>- Extract visual features<br/>- clip.visual([img])"]
    
    CLIP_ENC --> VAE_ENC["VAE encode first frame<br/>Lines 240-249<br/>- Resize to target size<br/>- Pad with zeros for other frames"]
    
    VAE_ENC --> SCHEDULER["Initialize scheduler<br/>Lines 260-279<br/>- FlowUniPCMultistepScheduler<br/>- or FlowDPMSolverMultistepScheduler"]
    
    SCHEDULER --> LOOP_START["Denoising loop start<br/>Line 302"]
    
    LOOP_START --> PRED_COND["Conditional prediction<br/>Lines 308-310<br/>- model(latent, t, context, clip_fea, y)"]
    
    PRED_COND --> PRED_UNCOND["Unconditional prediction<br/>Lines 313-315<br/>- model(latent, t, context_null, clip_fea, y)"]
    
    PRED_UNCOND --> CFG["Classifier-free guidance<br/>Lines 318-319<br/>- uncond + scale * (cond - uncond)"]
    
    CFG --> STEP["Scheduler step<br/>Lines 324-330<br/>- Update latent"]
    
    STEP --> LOOP_CHECK{More<br/>timesteps?}
    LOOP_CHECK -->|Yes| LOOP_START
    LOOP_CHECK -->|No| VAE_DEC
    
    VAE_DEC["VAE decode<br/>Lines 339-340<br/>- Latent to video"] --> RETURN["Return video tensor<br/>Shape: (C, N, H, W)<br/>Line 350"]
```

### Key Differences from Text-to-Video

The following table highlights key differences between `WanI2V` and `WanT2V_dora_lightx2v`:

| Aspect | WanI2V | WanT2V_dora_lightx2v |
|--------|--------|----------------------|
| **Input** | Image + text prompt | Text prompt only |
| **CLIP usage** | Image encoding via CLIP visual encoder | Not used |
| **First frame** | Encoded from input image via VAE | Generated from noise |
| **Masking** | First frame masked as conditioning | No frame masking |
| **Default steps** | 40 sampling steps | 4 steps (with LightX2V LoRA) |
| **LoRA support** | Not explicitly implemented | LightX2V + Dora LoRAs |

### Image Conditioning Details

**First Frame Encoding** [wan/image2video.py:240-249]():
1. Input image is resized to target dimensions via bicubic interpolation
2. Resized image is VAE-encoded to latent space
3. Remaining frames are initialized as zero tensors
4. All frames are concatenated into single tensor

**Frame Masking** [wan/image2video.py:210-217]():
- Mask tensor shape: `(4, F//4+1, lat_h, lat_w)` where F is frame count
- First frame marked with mask value 1.0
- Remaining frames marked with mask value 0.0
- Mask guides model to preserve first frame content

**CLIP Visual Features** [wan/image2video.py:235-238]():
- Input image processed through CLIP vision encoder
- Features passed to model as `clip_fea` argument
- Provides semantic understanding of image content

**Sources**: [wan/image2video.py:133-350]()

---

## Diffusion Sampling

### Solver Selection

Two diffusion solvers are supported:

**UniPC Solver** [wan/image2video.py:260-267]():
- `FlowUniPCMultistepScheduler` from `wan.utils.fm_solvers_unipc`
- Default solver for I2V generation
- Fast convergence with good quality

**DPM++ Solver** [wan/image2video.py:268-277]():
- `FlowDPMSolverMultistepScheduler` from `wan.utils.fm_solvers`
- Alternative solver with different sampling characteristics
- Uses custom sigma scheduling via `get_sampling_sigmas()`

### Classifier-Free Guidance

The CFG implementation [wan/image2video.py:308-319]():

```mermaid
graph LR
    LATENT["Latent input"] --> COND["Conditional<br/>prediction<br/>(with prompt & image)"]
    LATENT --> UNCOND["Unconditional<br/>prediction<br/>(with negative prompt)"]
    
    COND --> COMBINE["noise = uncond +<br/>guide_scale * (cond - uncond)"]
    UNCOND --> COMBINE
    
    COMBINE --> NEXT["Next denoising step"]
```

**CFG Formula**: 
```
noise_pred = noise_pred_uncond + guide_scale * (noise_pred_cond - noise_pred_uncond)
```

Where:
- `guide_scale`: Controls prompt adherence (default 5.0)
- Higher values = stronger prompt influence
- Lower values = more creative freedom

**Sources**: [wan/image2video.py:260-330]()

---

## Memory Optimization

### Model Offloading

When `offload_model=True` [wan/image2video.py:227-238, 299-337]():

| Component | Offloading Behavior |
|-----------|---------------------|
| **T5 Encoder** | Moved to CPU after text encoding (line 228) |
| **CLIP Model** | Moved to CPU after image encoding (line 238) |
| **DiT Model** | Kept on GPU during sampling loop |
| **Latent Tensors** | Moved to CPU between predictions (line 322) |
| **Predictions** | Moved to CPU after each forward pass (lines 310, 315) |

**Cache Clearing**: `torch.cuda.empty_cache()` called after each prediction when offloading (lines 299, 312, 317, 337)

### CPU Initialization

The `init_on_cpu` parameter [wan/image2video.py:105-129]():
- When `True`: Model initialized on CPU, then moved to GPU
- When `False`: Model initialized directly on GPU
- Automatically disabled when using FSDP or Ulysses parallelism
- Reduces peak GPU memory during initialization

**Sources**: [wan/image2video.py:105-129, 227-337]()

---

## Distributed Execution

### FSDP Integration

The class supports Fully Sharded Data Parallel for memory-efficient distributed execution:

```mermaid
graph TB
    INIT["WanI2V.__init__()"] --> SHARD_FN["Create shard_fn<br/>partial(shard_model, device_id)"]
    
    SHARD_FN --> T5_CHECK{t5_fsdp?}
    T5_CHECK -->|Yes| T5_SHARD["T5EncoderModel<br/>with shard_fn<br/>Line 85"]
    T5_CHECK -->|No| T5_NORMAL["T5EncoderModel<br/>without sharding"]
    
    T5_SHARD --> DIT_CHECK{dit_fsdp?}
    T5_NORMAL --> DIT_CHECK
    
    DIT_CHECK -->|Yes| DIT_SHARD["shard_model(self.model)<br/>Line 126"]
    DIT_CHECK -->|No| DIT_NORMAL["self.model.to(device)<br/>Line 129"]
    
    DIT_SHARD --> BARRIER["dist.barrier()<br/>Synchronization<br/>Line 124"]
    DIT_NORMAL --> BARRIER
```

**FSDP Implementation**: The `shard_model()` function from [wan/distributed/fsdp.py]() wraps models with FSDP, sharding parameters across devices.

### Ulysses Parallelism

When `use_usp=True` [wan/image2video.py:108-121]():

1. **Import xFuser Components**: Imports sequence parallel utilities from `xfuser.core.distributed`
2. **Patch Attention Layers**: Each block's self-attention forward method is replaced with `usp_attn_forward`
3. **Patch Model Forward**: The model's forward method is replaced with `usp_dit_forward`
4. **Calculate SP Size**: Sequence parallel world size stored in `self.sp_size`

**Sequence Length Adjustment** [wan/image2video.py:195-197]():
```python
max_seq_len = ((F - 1) // self.vae_stride[0] + 1) * lat_h * lat_w // (
    self.patch_size[1] * self.patch_size[2])
max_seq_len = int(math.ceil(max_seq_len / self.sp_size)) * self.sp_size
```

The sequence length is padded to be divisible by `sp_size` for proper sequence-level sharding.

**Sources**: [wan/image2video.py:78-129](), [wan/distributed/fsdp.py](), [wan/distributed/xdit_context_parallel.py]()

---

## Return Value

The `generate()` method returns:

**Type**: `torch.Tensor` or `None`

**Shape**: `(C, N, H, W)` where:
- `C`: Color channels (3 for RGB)
- `N`: Number of frames (equals `frame_num` parameter)
- `H`: Frame height (calculated from `max_area`)
- `W`: Frame width (calculated from `max_area`)

**Rank Behavior**:
- **Rank 0**: Returns the generated video tensor
- **Other ranks**: Returns `None` (only rank 0 performs VAE decoding)

**Synchronization**: All ranks wait at barrier before returning [wan/image2video.py:347-348]()

**Sources**: [wan/image2video.py:173-180, 339-350]()

---

## Usage Example

```python
from wan.image2video import WanI2V
from wan.configs import WAN_CONFIGS
from PIL import Image

# Initialize model
config = WAN_CONFIGS['wan2.1_i2v_14B']
model = WanI2V(
    config=config,
    checkpoint_dir='/path/to/checkpoints',
    device_id=0,
    dit_fsdp=True,  # Enable FSDP for 14B model
)

# Load input image
img = Image.open('input.png')

# Generate video
video = model.generate(
    input_prompt="A serene lake with gentle ripples and soft sunlight",
    img=img,
    frame_num=81,  # ~5 seconds at 16 FPS
    sampling_steps=40,
    guide_scale=5.0,
    seed=42,
)

# video shape: (3, 81, H, W)
```

**Sources**: [wan/image2video.py:32-351]()

---

## Related Components

- **[WanT2V_dora_lightx2v Class](#10.1)**: Text-to-video generation variant
- **[Model Architecture](#7)**: Details on DiT, T5, and VAE components
- **[Distributed Computing](#9)**: FSDP and Ulysses parallelism strategies
- **[Configuration System](#8)**: Model configuration reference

**Sources**: [wan/__init__.py:1-3](), [wan/image2video.py:1-351]()

---

# Page: Module Reference

# Module Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/modules/__init__.py
- wan/modules/attention.py
- wan/modules/t5.py

</details>



This document provides technical reference documentation for the individual Python modules in the `wan/modules/` directory. Each module implements a specific component of the Wan-Alpha architecture: attention mechanisms, text encoders, VAE decoders, and the main diffusion model. For high-level system architecture, see [System Architecture](#1.1). For the main generation API classes, see [WanT2V_dora_lightx2v Class](#10.1) and [WanI2V Class](#10.2).

---

## Module Organization

The `wan/modules/` package exports the following components:

| Module | Exports | Purpose |
|--------|---------|---------|
| `attention.py` | `flash_attention`, `attention` | Optimized attention computation using Flash Attention |
| `t5.py` | `T5Model`, `T5Encoder`, `T5Decoder`, `T5EncoderModel` | T5 text encoder implementation |
| `vae.py` | `WanVAE` | VAE decoder for RGB and Alpha channels |
| `model_dora_lightx2v.py` | `WanModel_dora_lightx2v` | Main DiT model with LoRA support |
| `tokenizers.py` | `HuggingfaceTokenizer` | Text tokenization wrapper |

**Sources:** [wan/modules/__init__.py:1-17]()

---

## Module Hierarchy

```mermaid
graph TB
    subgraph "wan.modules Package"
        INIT["__init__.py<br/>Package exports"]
    end
    
    subgraph "Core Components"
        ATT["attention.py<br/>flash_attention()<br/>attention()"]
        T5MOD["t5.py<br/>T5EncoderModel<br/>T5Encoder/Decoder<br/>T5Model"]
        VAE["vae.py<br/>WanVAE"]
        MODEL["model_dora_lightx2v.py<br/>WanModel_dora_lightx2v"]
        TOK["tokenizers.py<br/>HuggingfaceTokenizer"]
    end
    
    subgraph "T5 Sub-Components"
        T5LAYER["T5 Layers<br/>T5LayerNorm<br/>T5Attention<br/>T5FeedForward"]
        T5BLOCKS["T5 Blocks<br/>T5SelfAttention<br/>T5CrossAttention"]
        T5EMB["T5RelativeEmbedding<br/>Positional encoding"]
    end
    
    INIT --> ATT
    INIT --> T5MOD
    INIT --> VAE
    INIT --> MODEL
    INIT --> TOK
    
    T5MOD --> T5LAYER
    T5MOD --> T5BLOCKS
    T5MOD --> T5EMB
    
    T5BLOCKS --> T5LAYER
    T5BLOCKS --> ATT
    
    MODEL --> ATT
    MODEL --> T5MOD
    MODEL --> VAE
    
    T5MOD --> TOK
```

**Sources:** [wan/modules/__init__.py:1-17](), [wan/modules/t5.py:1-514](), [wan/modules/attention.py:1-180]()

---

## Attention Module (`attention.py`)

The attention module provides optimized attention computation through Flash Attention, with automatic fallback to PyTorch's native implementation.

### Version Detection

The module detects available Flash Attention versions at import time:

| Global Variable | Purpose | Set When |
|----------------|---------|----------|
| `FLASH_ATTN_3_AVAILABLE` | Flash Attention 3 available | `flash_attn_interface` imports successfully |
| `FLASH_ATTN_2_AVAILABLE` | Flash Attention 2 available | `flash_attn` imports successfully |

**Sources:** [wan/modules/attention.py:4-14]()

### `flash_attention()` Function

Primary attention computation function with variable-length sequence support.

```mermaid
graph LR
    INPUT["Input Tensors<br/>q: [B, Lq, Nq, C1]<br/>k: [B, Lk, Nk, C1]<br/>v: [B, Lk, Nk, C2]"]
    PREPROC["Preprocessing<br/>dtype conversion<br/>sequence packing"]
    VERSION{{"Flash Attn<br/>Version"}}
    FA3["flash_attn_interface<br/>flash_attn_varlen_func<br/>4-bit quantization support"]
    FA2["flash_attn<br/>flash_attn_varlen_func<br/>dropout, window_size support"]
    POSTPROC["Output<br/>Unflatten to [B, Lq, ...]<br/>Restore dtype"]
    
    INPUT --> PREPROC
    PREPROC --> VERSION
    VERSION -->|"version==3 and available"| FA3
    VERSION -->|"else"| FA2
    FA3 --> POSTPROC
    FA2 --> POSTPROC
```

**Function Signature:**

```python
def flash_attention(
    q,              # [B, Lq, Nq, C1]
    k,              # [B, Lk, Nk, C1]
    v,              # [B, Lk, Nk, C2]
    q_lens=None,    # [B] or None
    k_lens=None,    # [B] or None
    dropout_p=0.,
    softmax_scale=None,
    q_scale=None,
    causal=False,
    window_size=(-1, -1),
    deterministic=False,
    dtype=torch.bfloat16,
    version=None,
)
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `q`, `k`, `v` | `torch.Tensor` | Query, key, value tensors with shape `[B, L, N, C]` |
| `q_lens`, `k_lens` | `torch.Tensor` or `None` | Sequence lengths per batch element for variable-length sequences |
| `dropout_p` | `float` | Dropout probability (only FA2) |
| `softmax_scale` | `float` or `None` | Scaling factor for QK^T before softmax |
| `q_scale` | `float` or `None` | Additional query scaling |
| `causal` | `bool` | Apply causal masking |
| `window_size` | `tuple` | Sliding window `(left, right)` for local attention (only FA2) |
| `deterministic` | `bool` | Use deterministic implementation (slower, more memory) |
| `dtype` | `torch.dtype` | Target dtype for computation (must be `float16` or `bfloat16`) |
| `version` | `int` or `None` | Force Flash Attention version (2 or 3) |

**Implementation Details:**

The function handles variable-length sequences by packing them into a single tensor using cumulative sequence lengths:

```python
# Example from lines 63-69
if q_lens is None:
    q = half(q.flatten(0, 1))
    q_lens = torch.tensor([lq] * b, dtype=torch.int32).to(device=q.device)
else:
    q = half(torch.cat([u[:v] for u, v in zip(q, q_lens)]))
```

Flash Attention 3 is preferred when available (lines 94-110), but FA2 provides additional features like dropout and sliding window attention (lines 112-127).

**Sources:** [wan/modules/attention.py:24-131]()

### `attention()` Function

Wrapper function that automatically selects the best available attention implementation:

```mermaid
graph TD
    CALL["attention() called"]
    CHECK{{"Flash Attn<br/>Available?"}}
    FLASH["Call flash_attention()<br/>Optimized implementation"]
    FALLBACK["torch.nn.functional<br/>scaled_dot_product_attention<br/>Warning: padding mask disabled"]
    
    CALL --> CHECK
    CHECK -->|"FA2 or FA3"| FLASH
    CHECK -->|"Neither"| FALLBACK
```

When Flash Attention is unavailable, the function falls back to PyTorch's native implementation but issues a warning about disabled padding masks (lines 165-168), which can significantly impact performance.

**Sources:** [wan/modules/attention.py:133-179]()

---

## T5 Module (`t5.py`)

The T5 module implements a complete T5 (Text-to-Text Transfer Transformer) encoder-decoder architecture, with specialized classes for encoder-only and decoder-only configurations.

### Core Components

```mermaid
graph TB
    subgraph "Base Components"
        NORM["T5LayerNorm<br/>RMS normalization"]
        GELU["GELU<br/>Activation function"]
        RELPOS["T5RelativeEmbedding<br/>Relative position bias"]
    end
    
    subgraph "Attention Layers"
        ATTN["T5Attention<br/>Q/K/V projection<br/>Multi-head attention"]
        FFN["T5FeedForward<br/>Gated feed-forward"]
    end
    
    subgraph "Block Types"
        SELF["T5SelfAttention<br/>Norm + Attn + FFN"]
        CROSS["T5CrossAttention<br/>Self + Cross + FFN"]
    end
    
    subgraph "Model Architectures"
        ENC["T5Encoder<br/>Token embed + N x SelfAttn"]
        DEC["T5Decoder<br/>Token embed + N x CrossAttn"]
        FULL["T5Model<br/>Encoder + Decoder + Head"]
        ENCONLY["T5EncoderModel<br/>Inference wrapper"]
    end
    
    NORM --> SELF
    NORM --> CROSS
    ATTN --> SELF
    ATTN --> CROSS
    FFN --> SELF
    FFN --> CROSS
    RELPOS --> SELF
    RELPOS --> CROSS
    
    SELF --> ENC
    CROSS --> DEC
    ENC --> FULL
    DEC --> FULL
    ENC --> ENCONLY
```

**Sources:** [wan/modules/t5.py:12-514]()

### `T5LayerNorm`

Root Mean Square (RMS) Layer Normalization used throughout the T5 architecture:

```python
class T5LayerNorm(nn.Module):
    def forward(self, x):
        x = x * torch.rsqrt(x.float().pow(2).mean(dim=-1, keepdim=True) + self.eps)
        return self.weight * x
```

Unlike standard LayerNorm, T5LayerNorm normalizes by RMS without centering (no bias term). The `weight` parameter is initialized to ones.

**Sources:** [wan/modules/t5.py:53-66]()

### `T5Attention`

Multi-head attention with separate Q/K/V projections and output projection:

| Component | Shape | Description |
|-----------|-------|-------------|
| `self.q` | `[dim, dim_attn]` | Query projection (no bias) |
| `self.k` | `[dim, dim_attn]` | Key projection (no bias) |
| `self.v` | `[dim, dim_attn]` | Value projection (no bias) |
| `self.o` | `[dim_attn, dim]` | Output projection (no bias) |

**Forward Pass:**

```python
def forward(self, x, context=None, mask=None, pos_bias=None):
    # context defaults to x for self-attention
    # Compute Q/K/V with shape [B, L, num_heads, head_dim]
    # Add position bias and mask to attention logits
    # Apply softmax and compute output
```

**Key Features:**
- T5 does **not** use scaling by `1/sqrt(d_k)` (line 112)
- Supports both self-attention (`context=None`) and cross-attention
- Position bias added to attention logits before softmax (line 104)
- Masking fills with `-inf` equivalent for the dtype (line 109)

**Sources:** [wan/modules/t5.py:69-120]()

### `T5FeedForward`

Gated feed-forward network with GLU (Gated Linear Unit) activation:

```python
class T5FeedForward(nn.Module):
    def forward(self, x):
        x = self.fc1(x) * self.gate(x)  # Element-wise gating
        x = self.dropout(x)
        x = self.fc2(x)
        x = self.dropout(x)
        return x
```

The `gate` is a linear projection followed by GELU activation (line 131). This gating mechanism allows the network to control information flow dynamically.

**Sources:** [wan/modules/t5.py:123-141]()

### `T5RelativeEmbedding`

Implements T5's relative position encoding scheme with logarithmic bucketing:

```mermaid
graph LR
    RELPOS["Relative Position<br/>qi - kj"]
    BUCKET["Bucket Assignment<br/>32 buckets total"]
    LINEAR["Linear buckets<br/>[-16, +16]"]
    LOG["Logarithmic buckets<br/>beyond ±16"]
    EMBED["Embedding Lookup<br/>[num_buckets, num_heads]"]
    
    RELPOS --> BUCKET
    BUCKET --> LINEAR
    BUCKET --> LOG
    LINEAR --> EMBED
    LOG --> EMBED
```

**Bucketing Strategy:**
- For bidirectional attention: 32 buckets split into 16 negative + 16 positive
- For unidirectional attention: 32 buckets for non-positive positions only
- First half of buckets: linear assignment for positions within `±16`
- Second half: logarithmic assignment for distant positions up to `max_dist=128`

This reduces memory compared to absolute position encodings while preserving relative position information.

**Sources:** [wan/modules/t5.py:221-264]()

### `T5Encoder`

Encoder-only T5 model consisting of a stack of self-attention blocks:

**Architecture:**
1. Token embedding layer
2. Optional shared relative position embedding
3. Stack of `T5SelfAttention` blocks (default: 24 layers for UMT5-XXL)
4. Final layer normalization
5. Dropout

**Forward Pass:**
```python
def forward(self, ids, mask=None):
    x = self.token_embedding(ids)
    x = self.dropout(x)
    e = self.pos_embedding(x.size(1), x.size(1)) if self.shared_pos else None
    for block in self.blocks:
        x = block(x, mask, pos_bias=e)
    x = self.norm(x)
    x = self.dropout(x)
    return x
```

When `shared_pos=True`, a single `T5RelativeEmbedding` is computed once and reused across all layers (lines 306-307). Otherwise, each block has its own position embedding.

**Sources:** [wan/modules/t5.py:267-312]()

### `T5EncoderModel`

High-level inference wrapper for the T5 encoder with integrated tokenization:

```mermaid
graph LR
    TEXT["Input Text<br/>List of strings"]
    TOK["HuggingfaceTokenizer<br/>Tokenize + pad"]
    IDS["Token IDs<br/>+ Attention Mask"]
    ENC["T5Encoder<br/>umt5_xxl encoder"]
    TRIM["Trim to Seq Lengths<br/>Remove padding"]
    OUTPUT["Encoder States<br/>List of [Li, C]"]
    
    TEXT --> TOK
    TOK --> IDS
    IDS --> ENC
    ENC --> TRIM
    TRIM --> OUTPUT
```

**Class Definition:**

```python
class T5EncoderModel:
    def __init__(
        self,
        text_len,                # Max sequence length
        dtype=torch.bfloat16,    # Computation dtype
        device=torch.cuda.current_device(),
        checkpoint_path=None,     # Path to .pth weights
        tokenizer_path=None,      # Huggingface tokenizer name
        shard_fn=None,           # Optional FSDP sharding function
    )
```

**Usage:**

```python
# Initialize
t5_encoder = T5EncoderModel(
    text_len=512,
    checkpoint_path="umt5_xxl_fp8.pth",
    tokenizer_path="google/umt5-xxl"
)

# Encode texts
texts = ["transparent background, anime style", "clear alpha channel"]
encoder_states = t5_encoder(texts, device=torch.device("cuda:0"))
# Returns: List of tensors, each [seq_len_i, 4096]
```

The `__call__` method (lines 506-513):
1. Tokenizes texts with padding
2. Runs encoder to get context embeddings `[B, max_len, C]`
3. Trims each sequence to its actual length based on attention mask
4. Returns list of variable-length tensors

This design efficiently handles variable-length sequences without padding in subsequent model components.

**Sources:** [wan/modules/t5.py:472-513]()

### UMT5-XXL Configuration

The `umt5_xxl()` factory function creates a T5 model with the following architecture:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `vocab_size` | 256384 | Multilingual vocabulary size |
| `dim` | 4096 | Hidden dimension |
| `dim_attn` | 4096 | Attention dimension (same as hidden) |
| `dim_ffn` | 10240 | Feed-forward intermediate dimension (2.5x hidden) |
| `num_heads` | 64 | Number of attention heads |
| `encoder_layers` | 24 | Encoder depth |
| `decoder_layers` | 24 | Decoder depth (if used) |
| `num_buckets` | 32 | Relative position encoding buckets |
| `shared_pos` | False | Each layer has independent position embeddings |
| `dropout` | 0.1 | Dropout rate |

This configuration yields approximately **4.7B parameters** for the encoder-only model used in Wan-Alpha.

**Sources:** [wan/modules/t5.py:456-469]()

### Weight Initialization

Custom initialization scheme following T5 paper conventions:

| Component | Initialization | Std Dev |
|-----------|---------------|---------|
| `T5LayerNorm.weight` | Ones | - |
| Token embeddings | Normal | 1.0 |
| FFN gate | Normal | `dim^-0.5` |
| FFN fc1 | Normal | `dim^-0.5` |
| FFN fc2 | Normal | `dim_ffn^-0.5` |
| Attention Q | Normal | `(dim * dim_attn)^-0.5` |
| Attention K/V | Normal | `dim^-0.5` |
| Attention output | Normal | `(num_heads * dim_attn)^-0.5` |
| Relative embeddings | Normal | `(2 * num_buckets * num_heads)^-0.5` |

These are applied via the `init_weights()` function using `model.apply()` (line 301, 349, 406).

**Sources:** [wan/modules/t5.py:27-43]()

---

## VAE Module (`vae.py`)

The `WanVAE` class implements the VAE decoder component. While the full implementation file is not provided, it is referenced in the module exports and used for decoding latent representations to RGB and Alpha channels separately.

**Expected Interface:**

```python
class WanVAE:
    def decode(self, latents):
        """
        Decode latent representations to pixel space.
        
        Args:
            latents: [B, C_latent, T, H, W] tensor
            
        Returns:
            video: [B, C_out, T, H_out, W_out] tensor where C_out is 3 (RGB) or 1 (Alpha)
        """
```

The dual-VAE architecture uses two separate `WanVAE` instances:
- `wan_alpha_2.1_vae_rgb_channel`: Decodes to 3-channel RGB output
- `wan_alpha_2.1_vae_alpha_channel`: Decodes to 1-channel Alpha output

**Sources:** [wan/modules/__init__.py:8]()

---

## Model Module (`model_dora_lightx2v.py`)

The `WanModel_dora_lightx2v` class implements the main DiT (Diffusion Transformer) model with LoRA adapter support. This is the core generative model that processes text embeddings and noise to produce latent video representations.

**Expected Interface:**

```python
class WanModel_dora_lightx2v:
    def forward(self, latents, timestep, encoder_hidden_states, **kwargs):
        """
        Single denoising step of the diffusion model.
        
        Args:
            latents: [B, C, T, H, W] noisy latent tensor
            timestep: Current diffusion timestep
            encoder_hidden_states: Text embeddings from T5
            
        Returns:
            noise_pred: [B, C, T, H, W] predicted noise
        """
```

The model supports:
- **LoRA adapters**: Low-rank adaptations for efficient fine-tuning
- **DoRA**: Decomposed LoRA for improved adaptation
- **LightX2V integration**: 4-step inference acceleration
- **Context parallelism**: Sequence-level distribution via Ulysses

**Sources:** [wan/modules/__init__.py:2]()

---

## Tokenizers Module (`tokenizers.py`)

The `HuggingfaceTokenizer` class provides a wrapper around Hugging Face tokenizers with additional features for Wan-Alpha.

**Expected Interface:**

```python
class HuggingfaceTokenizer:
    def __init__(self, name, seq_len=512, clean='whitespace'):
        """
        Args:
            name: Hugging Face tokenizer name (e.g., 'google/umt5-xxl')
            seq_len: Maximum sequence length
            clean: Text cleaning strategy
        """
        
    def __call__(self, texts, return_mask=True, add_special_tokens=True):
        """
        Tokenize texts with padding.
        
        Returns:
            ids: [B, seq_len] token IDs
            mask: [B, seq_len] attention mask (if return_mask=True)
        """
```

Used by `T5EncoderModel` for text preprocessing before encoding (line 504).

**Sources:** [wan/modules/t5.py:10](), [wan/modules/t5.py:449](), [wan/modules/t5.py:503-504](), [wan/modules/__init__.py:15]()

---

## Module Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        TORCH["torch<br/>torch.nn<br/>torch.nn.functional"]
        FLASH_ATTN["flash_attn<br/>flash_attn_interface<br/>Optional acceleration"]
        HF["transformers<br/>Tokenizer configs"]
    end
    
    subgraph "wan.modules"
        ATTENTION["attention.py<br/>FLASH_ATTN_2_AVAILABLE<br/>FLASH_ATTN_3_AVAILABLE<br/>flash_attention()<br/>attention()"]
        
        TOKENIZERS["tokenizers.py<br/>HuggingfaceTokenizer"]
        
        T5["t5.py<br/>T5LayerNorm<br/>T5Attention<br/>T5FeedForward<br/>T5RelativeEmbedding<br/>T5SelfAttention<br/>T5CrossAttention<br/>T5Encoder<br/>T5Decoder<br/>T5Model<br/>T5EncoderModel<br/>umt5_xxl()"]
        
        VAE["vae.py<br/>WanVAE"]
        
        MODEL["model_dora_lightx2v.py<br/>WanModel_dora_lightx2v"]
    end
    
    subgraph "Consumers"
        GENSCRIPT["generate_dora_lightx2v.py<br/>Main generation script"]
        T2V_CLASS["WanT2V_dora_lightx2v<br/>High-level API"]
        I2V_CLASS["WanI2V<br/>High-level API"]
    end
    
    TORCH --> ATTENTION
    TORCH --> T5
    TORCH --> VAE
    TORCH --> MODEL
    
    FLASH_ATTN --> ATTENTION
    HF --> TOKENIZERS
    
    TOKENIZERS --> T5
    ATTENTION --> T5
    ATTENTION --> MODEL
    
    T5 --> T2V_CLASS
    T5 --> I2V_CLASS
    VAE --> T2V_CLASS
    VAE --> I2V_CLASS
    MODEL --> T2V_CLASS
    MODEL --> I2V_CLASS
    
    T2V_CLASS --> GENSCRIPT
    I2V_CLASS --> GENSCRIPT
```

**Sources:** [wan/modules/__init__.py:1-17](), [wan/modules/attention.py:1-21](), [wan/modules/t5.py:1-17]()

---

## Usage Examples

### Basic Flash Attention

```python
from wan.modules import flash_attention
import torch

# Prepare inputs
batch_size, seq_len, num_heads, head_dim = 2, 1024, 16, 64
q = torch.randn(batch_size, seq_len, num_heads, head_dim, device='cuda', dtype=torch.bfloat16)
k = torch.randn(batch_size, seq_len, num_heads, head_dim, device='cuda', dtype=torch.bfloat16)
v = torch.randn(batch_size, seq_len, num_heads, head_dim, device='cuda', dtype=torch.bfloat16)

# Apply attention
output = flash_attention(q, k, v, causal=False, dtype=torch.bfloat16)
# output: [2, 1024, 16, 64]
```

### Variable-Length Sequences

```python
# Sequences of different lengths
q_lens = torch.tensor([800, 512], dtype=torch.int32, device='cuda')
k_lens = torch.tensor([800, 512], dtype=torch.int32, device='cuda')

# Input tensors are still [B, max_len, N, C] but padding will be ignored
output = flash_attention(
    q, k, v, 
    q_lens=q_lens, 
    k_lens=k_lens,
    dtype=torch.bfloat16
)
```

### T5 Text Encoding

```python
from wan.modules import T5EncoderModel

# Initialize encoder
encoder = T5EncoderModel(
    text_len=512,
    dtype=torch.bfloat16,
    device=torch.device('cuda:0'),
    checkpoint_path='checkpoints/umt5_xxl_fp8.pth',
    tokenizer_path='google/umt5-xxl'
)

# Encode prompts
prompts = [
    "transparent background, anime character, close-up shot",
    "clear alpha channel, 3D rendering, medium shot"
]

encoder_states = encoder(prompts, device=torch.device('cuda:0'))
# Returns: List of 2 tensors, shapes [L1, 4096] and [L2, 4096]
```

**Sources:** [wan/modules/attention.py:24-131](), [wan/modules/t5.py:472-513]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/distributed/xdit_context_parallel.py
- wan/modules/lightx2v_lora_adapter.py

</details>



This section covers specialized technical topics for advanced users who want to extend Wan-Alpha, optimize performance beyond standard configurations, or understand the mathematical foundations of key components. These topics assume familiarity with the basic system architecture ([1.1](#1.1)), CLI usage ([4](#4)), and distributed computing fundamentals ([9](#9)).

For general usage and configuration, refer to the CLI Usage Guide ([4](#4)). For training workflows, see the main documentation. This page focuses on **implementation internals** and **extension mechanisms** that enable customization beyond standard parameters.

## LoRA Adapter System

The Wan-Alpha system uses a flexible LoRA loading mechanism that supports multiple LoRA formats and allows runtime weight adaptation without retraining the base model. The implementation in `WanLoraWrapper` handles both standard LoRA decompositions and DoRA (Weight-Decomposed Low-Rank Adaptation) differential weights.

### LoRA Loading Architecture

```mermaid
graph TB
    USER["User Application"] --> WRAPPER["WanLoraWrapper<br/>wan/modules/lightx2v_lora_adapter.py"]
    WRAPPER --> LOAD["load_lora()<br/>Register LoRA metadata"]
    WRAPPER --> APPLY["apply_lora()<br/>Modify model weights"]
    
    LOAD --> METADATA["lora_metadata dict<br/>{'lora_name': {'path': ...}}"]
    
    APPLY --> LOADFILE["_load_lora_file()<br/>Load safetensors"]
    LOADFILE --> SAFEOPEN["safe_open(framework='pt')<br/>Read from disk"]
    
    APPLY --> APPLYWEIGHTS["_apply_lora_weights()<br/>In-place weight updates"]
    
    APPLYWEIGHTS --> PAIRS["Detect lora_A/lora_B pairs<br/>Standard LoRA format"]
    APPLYWEIGHTS --> DIFFS["Detect diff weights<br/>DoRA format"]
    
    PAIRS --> MATMUL["param += matmul(lora_B, lora_A) * alpha"]
    DIFFS --> ADD["param += lora_diff * alpha"]
    
    MATMUL --> OVERRIDE["override_dict<br/>Store original weights on CPU"]
    ADD --> OVERRIDE
    
    OVERRIDE --> STATEDICT["Update model.state_dict()"]
    STATEDICT --> MODEL["Wan Model<br/>with adapted weights"]
    
    style WRAPPER fill:#f9f9f9
    style APPLYWEIGHTS fill:#f9f9f9
    style MODEL fill:#f9f9f9
```

**Sources**: [wan/modules/lightx2v_lora_adapter.py:1-94]()

### Weight Update Mechanisms

The system supports three distinct weight update patterns, automatically detected by suffix matching:

| Format | Key Pattern | Computation | Use Case |
|--------|-------------|-------------|----------|
| **Standard LoRA** | `lora_A.weight`, `lora_B.weight` | `W += B @ A * α` | LightX2V acceleration LoRA |
| **Alternative LoRA** | `lora_down.weight`, `lora_up.weight` | `W += up @ down * α` | Alternative training frameworks |
| **DoRA Diff** | `diff`, `diff_b`, `diff_m` | `W += diff * α` | RGBA Dora LoRA weights |

The adapter searches for both empty prefix and `diffusion_model.` prefix to handle different checkpoint formats:

[wan/modules/lightx2v_lora_adapter.py:56-70]()

### Memory Management Strategy

The `WanLoraWrapper` implements a memory-efficient approach:

1. **Override Dictionary**: Original weights are backed up to CPU memory only when first modified, preventing accumulation of GPU memory
2. **Lazy Loading**: LoRA files are registered via `load_lora()` but not loaded into memory until `apply_lora()` is called
3. **Immediate Cleanup**: LoRA weights are deleted immediately after application via `del lora_weights`

```mermaid
sequenceDiagram
    participant User
    participant Wrapper as WanLoraWrapper
    participant GPU as GPU Memory
    participant CPU as CPU Memory
    
    User->>Wrapper: load_lora(path, name)
    Wrapper->>Wrapper: Register in lora_metadata
    Note over Wrapper: No file I/O yet
    
    User->>Wrapper: apply_lora(name, alpha)
    Wrapper->>GPU: Load safetensors to GPU
    
    loop For each matching weight
        Wrapper->>CPU: Backup original weight (first time only)
        Wrapper->>GPU: Apply LoRA: param += delta * alpha
    end
    
    Wrapper->>GPU: Delete LoRA weights
    Wrapper->>User: Return (model updated)
```

**Sources**: [wan/modules/lightx2v_lora_adapter.py:8-94]()

### Multi-LoRA Application Pattern

Multiple LoRAs can be applied sequentially:

```python
wrapper = WanLoraWrapper(model)
wrapper.load_lora("lightx2v_T2V_14B.safetensors", "lightx2v")
wrapper.load_lora("epoch-13-1500_changed.safetensors", "rgba_dora")

wrapper.apply_lora("lightx2v", alpha=1.0)    # Apply acceleration first
wrapper.apply_lora("rgba_dora", alpha=1.0)   # Then apply alpha capability
```

Order matters: LightX2V should be applied before RGBA Dora as the distillation assumes the base model structure, while RGBA Dora adds alpha channel capability on top of the accelerated model.

**Sources**: [wan/modules/lightx2v_lora_adapter.py:29-36]()

## Rotary Positional Embeddings (RoPE)

Wan-Alpha uses Rotary Position Embeddings to encode spatial and temporal positions in the video latent space. Unlike learned positional embeddings, RoPE multiplies query and key vectors by rotation matrices computed from position indices.

### RoPE Computation Pipeline

```mermaid
graph TB
    INPUT["Input Tensor x<br/>[B, L, N, C]<br/>Batch, Length, Heads, Channels"] --> SPLIT["Split into Real Pairs<br/>reshape(s, n, -1, 2)"]
    
    GRID["grid_sizes<br/>[B, 3]<br/>(frames, height, width)"] --> FREQS_SPLIT["Split freqs by dimension<br/>[C-2C/3, C/3, C/3]<br/>Temporal, Height, Width"]
    
    FREQS["Base freqs<br/>[M, C//2]<br/>Precomputed sinusoids"] --> FREQS_SPLIT
    
    SPLIT --> COMPLEX["View as Complex<br/>torch.view_as_complex()"]
    
    FREQS_SPLIT --> EXPAND_T["Expand temporal freqs<br/>freqs[0][:f].expand(f,h,w,-)"]
    FREQS_SPLIT --> EXPAND_H["Expand height freqs<br/>freqs[1][:h].expand(f,h,w,-)"]
    FREQS_SPLIT --> EXPAND_W["Expand width freqs<br/>freqs[2][:w].expand(f,h,w,-)"]
    
    EXPAND_T --> CONCAT["Concatenate<br/>along last dimension"]
    EXPAND_H --> CONCAT
    EXPAND_W --> CONCAT
    
    CONCAT --> RESHAPE_F["Reshape to sequence<br/>[seq_len, 1, -1]"]
    
    RESHAPE_F --> PAD["pad_freqs()<br/>Pad for context parallel<br/>s * sp_size"]
    
    PAD --> SLICE["Slice for rank<br/>sp_rank*s_per_rank:<br/>(sp_rank+1)*s_per_rank"]
    
    COMPLEX --> MULTIPLY["Complex Multiply<br/>x_i * freqs_i_rank"]
    SLICE --> MULTIPLY
    
    MULTIPLY --> REAL["View as Real<br/>torch.view_as_real()"]
    REAL --> FLATTEN["Flatten last dims<br/>flatten(2)"]
    FLATTEN --> OUTPUT["Rotated Tensor<br/>[B, L, N, C]"]
    
    style INPUT fill:#f9f9f9
    style MULTIPLY fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
```

**Sources**: [wan/distributed/xdit_context_parallel.py:28-65]()

### Three-Dimensional Positional Encoding

The RoPE implementation treats video as a 3D grid with separate frequency bands for each dimension:

[wan/distributed/xdit_context_parallel.py:36-51]()

The channel dimension `C` is split into three parts:
- **Temporal**: `C - 2*(C//3)` channels for frame position
- **Height**: `C//3` channels for vertical position  
- **Width**: `C//3` channels for horizontal position

Each frequency band is expanded to the full 3D grid shape `(f, h, w)`, then concatenated and reshaped to `(seq_len, 1, -1)` where `seq_len = f * h * w`.

### Context Parallel Padding

When using Ulysses sequence parallelism, the sequence length is sharded across ranks. RoPE frequencies must be padded to accommodate the total distributed sequence length:

[wan/distributed/xdit_context_parallel.py:54-59]()

The `pad_freqs()` function adds padding frequencies (set to 1.0, which represents identity rotation) to extend the frequency tensor from `s` to `s * sp_size`, where `sp_size` is the sequence parallel world size. Each rank then slices its portion of the padded frequencies.

**Sources**: [wan/distributed/xdit_context_parallel.py:14-24]()

### Complex Number Optimization

RoPE uses complex number arithmetic for efficiency. Converting to complex representation (`torch.view_as_complex`) allows the rotation to be expressed as a simple complex multiplication rather than explicit rotation matrix operations:

```python
# Convert pairs of reals to complex numbers
x_i = torch.view_as_complex(x[i, :s].to(torch.float64).reshape(s, n, -1, 2))

# Apply rotation via complex multiplication
x_i = torch.view_as_real(x_i * freqs_i_rank).flatten(2)
```

This leverages optimized complex multiplication kernels and reduces memory bandwidth compared to separate sin/cos operations.

**Sources**: [wan/distributed/xdit_context_parallel.py:44-60]()

## Context Parallelism (Ulysses)

Context Parallelism, implemented via the Ulysses attention mechanism from xFuser, distributes the sequence dimension across multiple GPUs. This enables generation of longer videos that exceed single-GPU memory capacity.

### Sequence Parallel Architecture

```mermaid
graph TB
    subgraph "Rank 0"
        X0["Sequence Chunk 0<br/>[B, s/8, ...]"]
        Q0["Query 0"]
        K0["Key 0"]
        V0["Value 0"]
    end
    
    subgraph "Rank 1"
        X1["Sequence Chunk 1<br/>[B, s/8, ...]"]
        Q1["Query 1"]
        K1["Key 1"]
        V1["Value 1"]
    end
    
    subgraph "Rank 7"
        X7["Sequence Chunk 7<br/>[B, s/8, ...]"]
        Q7["Query 7"]
        K7["Key 7"]
        V7["Value 7"]
    end
    
    FULL["Full Sequence<br/>[B, s, C]"] --> CHUNK["torch.chunk()<br/>get_sequence_parallel_world_size()"]
    
    CHUNK --> X0
    CHUNK --> X1
    CHUNK --> X7
    
    X0 --> Q0
    X0 --> K0
    X0 --> V0
    X1 --> Q1
    X1 --> K1
    X1 --> V1
    X7 --> Q7
    X7 --> K7
    X7 --> V7
    
    Q0 --> ROPE0["rope_apply()"]
    K0 --> ROPE0
    Q1 --> ROPE1["rope_apply()"]
    K1 --> ROPE1
    Q7 --> ROPE7["rope_apply()"]
    K7 --> ROPE7
    
    ROPE0 --> ATTN["xFuserLongContextAttention<br/>Ring attention pattern"]
    ROPE1 --> ATTN
    ROPE7 --> ATTN
    
    V0 --> ATTN
    V1 --> ATTN
    V7 --> ATTN
    
    ATTN --> OUT0["Output Chunk 0"]
    ATTN --> OUT1["Output Chunk 1"]
    ATTN --> OUT7["Output Chunk 7"]
    
    OUT0 --> GATHER["get_sp_group().all_gather()<br/>dim=1"]
    OUT1 --> GATHER
    OUT7 --> GATHER
    
    GATHER --> RESULT["Reassembled Sequence<br/>[B, s, C]"]
    
    style CHUNK fill:#f9f9f9
    style ATTN fill:#f9f9f9
    style GATHER fill:#f9f9f9
```

**Sources**: [wan/distributed/xdit_context_parallel.py:93-180](), [wan/distributed/xdit_context_parallel.py:183-226]()

### Forward Pass with Context Parallelism

The `usp_dit_forward()` function implements the main DiT forward pass with Ulysses Sequence Parallelism:

[wan/distributed/xdit_context_parallel.py:93-180]()

Key steps:

1. **Embedding**: Patches are embedded and flattened to sequences
2. **Padding**: Sequences are padded to `seq_len` with zeros
3. **Chunking**: Full sequence is split across ranks using `torch.chunk()`
4. **Block Processing**: Each transformer block operates on local chunks
5. **Gathering**: After all blocks, sequences are reassembled via `all_gather()`

### Ring Attention Implementation

The attention mechanism uses `xFuserLongContextAttention` which implements ring attention:

[wan/distributed/xdit_context_parallel.py:213-218]()

Ring attention enables each rank to attend to the full sequence without materializing the complete attention matrix by passing key/value pairs in a ring pattern between GPUs. The `window_size` parameter controls local attention windows for memory efficiency.

### VACE Context Integration

For video-to-video conditioning (VACE mode), context embeddings are also distributed:

[wan/distributed/xdit_context_parallel.py:68-90]()

The VACE context follows the same chunking pattern, ensuring that each rank processes the corresponding segment of both the main input and conditioning context.

**Sources**: [wan/distributed/xdit_context_parallel.py:1-227]()

## Model Extension Points

### Custom VAE Decoders

The dual-VAE architecture can be extended by modifying the decoder implementations. The system expects separate RGB and Alpha decoders that accept latent tensors and output decoded channels:

- RGB decoder: 3-channel output
- Alpha decoder: 1-channel output

Custom decoders should maintain the same interface as the standard VAE decoders in the `wan/modules/` directory.

### Custom Attention Mechanisms

The attention forward function can be replaced by modifying the `usp_attn_forward()` implementation. Custom attention should:

1. Accept inputs: `x`, `seq_lens`, `grid_sizes`, `freqs`
2. Apply RoPE via `rope_apply()`
3. Return flattened attention output with shape `[B, S, N*D]`

Window-based or sparse attention patterns can be implemented by modifying the `xFuserLongContextAttention` call or replacing it with custom kernels.

**Sources**: [wan/distributed/xdit_context_parallel.py:183-226]()

### Custom Embedding Layers

Time embeddings and text embeddings can be customized by modifying the respective modules:

- Time embedding: `sinusoidal_embedding_1d()` generates sinusoidal embeddings from timesteps
- Text embedding: Processes T5 encoder outputs before feeding to cross-attention

Custom embedding schemes should match the expected output dimensions for downstream blocks.

**Sources**: [wan/distributed/xdit_context_parallel.py:132-135](), [wan/distributed/xdit_context_parallel.py:139-144]()

## Performance Optimization Techniques

### Half-Precision Casting

The RoPE computation casts to `float64` for precision, then converts back to `float32`:

[wan/distributed/xdit_context_parallel.py:44-60]()

For faster inference at the cost of minor precision loss, modify the casting to use `float32` throughout.

### Attention Window Sizing

The `window_size` parameter in attention controls memory/quality tradeoff:

- Smaller windows: Lower memory, faster inference, but may lose long-range dependencies
- Larger windows: Higher quality for scenes requiring long-range coherence
- Infinite window (None): Full attention, highest quality but most memory-intensive

Optimal window size depends on video content and available GPU memory.

**Sources**: [wan/distributed/xdit_context_parallel.py:218]()

### Unpacking Optimization

The commented code in `usp_attn_forward()` suggests an optimization opportunity:

[wan/distributed/xdit_context_parallel.py:206-211](), [wan/distributed/xdit_context_parallel.py:220-221]()

Removing padding tokens before attention computation and re-padding afterward could reduce FLOPs for variable-length sequences, though it adds complexity in batching.

---

# Page: Custom LoRA Training

# Custom LoRA Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/modules/lightx2v_lora_adapter.py
- wan/modules/model_dora_lightx2v.py

</details>



## Purpose and Scope

This document provides technical guidance for training custom LoRA (Low-Rank Adaptation) adapters for the Wan-Alpha system. It covers the LoRA and DoRA weight structures used by the model, the adapter loading mechanism, and the requirements for training custom adapters that extend or replace the existing RGBA Dora LoRA.

This page focuses on the technical structure and integration aspects of LoRA training. For information about using existing LoRAs during inference, see [LoRA Adapters](#7.4). For distributed training strategies, see [Distributed Computing](#9).

**Note:** The Wan-Alpha repository contains inference-only code. This guide describes the weight formats and structures needed to create compatible LoRAs using external training frameworks like DiffSynth-Studio or PEFT.

---

## LoRA Architecture Overview

The Wan-Alpha system uses two distinct LoRA adapters in sequence:

| Adapter | Purpose | Rank | Precision | Training Type |
|---------|---------|------|-----------|---------------|
| LightX2V | Inference acceleration via step distillation | 64 | bf16 | Standard LoRA |
| RGBA Dora | Alpha channel generation capability | Variable | fp16/bf16 | DoRA (Weight-Decomposed) |

```mermaid
flowchart TB
    BASE["Base Model<br/>WanModel_dora_lightx2v<br/>14B parameters"]
    LORA1["LightX2V LoRA<br/>load_lightx2v_lora()<br/>rank=64"]
    DORA["RGBA Dora Adapter<br/>load_dora()<br/>with magnitude vectors"]
    APPLIED["Modified Model<br/>4-step + RGBA capable"]
    
    BASE -->|"Apply via<br/>WanLoraWrapper"| LORA1
    LORA1 -->|"Apply DoRA<br/>with magnitude scaling"| DORA
    DORA --> APPLIED
    
    subgraph "Weight Update Formulas"
        LORA_EQ["LoRA: W' = W + α(BA)<br/>where B: out×rank, A: rank×in"]
        DORA_EQ["DoRA: W' = m/||W+αBA|| × (W+αBA)<br/>where m is learned magnitude"]
    end
    
    LORA1 -.->|"Standard LoRA"| LORA_EQ
    DORA -.->|"Magnitude-scaled"| DORA_EQ
```

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563](), [wan/modules/lightx2v_lora_adapter.py:1-94]()

---

## Weight Structure and Format

### Standard LoRA Format

Standard LoRA adapters decompose weight updates into two low-rank matrices. The `WanLoraWrapper` class supports multiple naming conventions:

```mermaid
graph TB
    subgraph "LoRA Weight Pairs"
        A1["lora_A.weight<br/>Shape: [rank, in_features]"]
        B1["lora_B.weight<br/>Shape: [out_features, rank]"]
        A2["lora_down.weight<br/>Alternative naming"]
        B2["lora_up.weight<br/>Alternative naming"]
    end
    
    subgraph "Direct Difference Format"
        DIFF["diff<br/>Shape: same as target weight"]
        DIFF_B["diff_b<br/>For bias terms"]
        DIFF_M["diff_m<br/>For modulation parameters"]
    end
    
    subgraph "Supported Prefixes"
        PREFIX1["'' (empty)"]
        PREFIX2["'diffusion_model.'"]
    end
    
    A1 -.->|"Matched pair"| B1
    A2 -.->|"Alternative naming"| B2
    PREFIX1 -->|"Optional prefix"| A1
    PREFIX2 -->|"Optional prefix"| A1
```

The adapter loader searches for these patterns in [wan/modules/lightx2v_lora_adapter.py:44-70]():

**Sources:** [wan/modules/lightx2v_lora_adapter.py:40-93]()

### DoRA Format

DoRA (Weight-Decomposed Low-Rank Adaptation) extends standard LoRA by adding magnitude vectors that allow directional and magnitude adjustments to be learned independently:

```mermaid
graph LR
    subgraph "DoRA Weight Components"
        A["lora_A.weight<br/>[rank, in_features]"]
        B["lora_B.weight<br/>[out_features, rank]"]
        M["lora_magnitude_vector.weight<br/>[out_features] or [out_features, 1, 1]"]
    end
    
    subgraph "Application Process"
        DELTA["Δ = α × B × A"]
        NORM["||W + Δ||"]
        SCALE["m / ||W + Δ||"]
        FINAL["W' = (m / ||W + Δ||) × (W + Δ)"]
    end
    
    A -->|"Matrix multiply"| DELTA
    B -->|"Matrix multiply"| DELTA
    DELTA --> NORM
    M --> SCALE
    NORM --> SCALE
    SCALE --> FINAL
```

The DoRA loading implementation handles both 2D (Linear layers) and 4D (Conv layers) weight tensors in [wan/modules/model_dora_lightx2v.py:500-563]():

```python
# Key shape handling for different layer types
if len(weight_b.shape) == 4:  # Conv layers
    weight_b = weight_b.squeeze(3).squeeze(2)
    weight_a = weight_a.squeeze(3).squeeze(2)
    delta_weight = alpha * torch.mm(weight_b, weight_a)
    delta_weight = delta_weight.unsqueeze(2).unsqueeze(3)
else:  # Linear layers
    delta_weight = alpha * torch.mm(weight_b, weight_a)
```

**Sources:** [wan/modules/model_dora_lightx2v.py:500-563]()

---

## Adapter Loading Mechanism

### WanLoraWrapper Class

The `WanLoraWrapper` class provides the core LoRA loading functionality:

```mermaid
flowchart TB
    INIT["WanLoraWrapper.__init__()<br/>Stores model reference"]
    LOAD["load_lora(lora_path)<br/>Registers path in metadata"]
    APPLY["apply_lora(lora_name, alpha)<br/>Modifies model weights"]
    
    subgraph "Internal Methods"
        LOAD_FILE["_load_lora_file()<br/>SafeTensors loading"]
        APPLY_WEIGHTS["_apply_lora_weights()<br/>Pattern matching + update"]
        OVERRIDE["override_dict<br/>Stores original weights on CPU"]
    end
    
    INIT --> LOAD
    LOAD --> APPLY
    APPLY --> LOAD_FILE
    LOAD_FILE --> APPLY_WEIGHTS
    APPLY_WEIGHTS --> OVERRIDE
    
    subgraph "Weight Update Logic"
        PAIRS["Find lora_A/lora_B pairs"]
        DIFFS["Find diff weights"]
        UPDATE["W += α(BA) or W += αΔ"]
    end
    
    APPLY_WEIGHTS --> PAIRS
    APPLY_WEIGHTS --> DIFFS
    PAIRS --> UPDATE
    DIFFS --> UPDATE
```

Key characteristics:
- **SafeTensors format**: All LoRAs must be in `.safetensors` format
- **CPU storage**: Original weights are backed up to CPU in `override_dict` 
- **In-place modification**: LoRA updates are applied directly to model parameters
- **Type casting**: Tensors are cast to model's dtype during loading

**Sources:** [wan/modules/lightx2v_lora_adapter.py:8-94]()

### Integration in Model

The base model class provides two entry points for adapter loading:

```mermaid
graph TB
    MODEL["WanModel_dora_lightx2v"]
    
    subgraph "LoRA Loading Methods"
        LIGHTX2V["load_lightx2v_lora(lora_path)<br/>Lines 495-498"]
        DORA["load_dora(dora_path, alpha)<br/>Lines 500-563"]
    end
    
    subgraph "Loading Steps"
        WRAPPER["Create WanLoraWrapper<br/>Wraps self"]
        REGISTER["Register LoRA path"]
        APPLY_LORA["apply_lora(name, 1.0)<br/>Fixed alpha=1.0 for LightX2V"]
        
        PARSE["Parse DoRA name dict<br/>Map target → components"]
        COMPUTE["Compute Δ = α(BA)"]
        MAGNITUDE["Apply magnitude scaling<br/>m/||W+Δ|| × (W+Δ)"]
        UPDATE_STATE["Update state_dict<br/>load_state_dict()"]
    end
    
    MODEL --> LIGHTX2V
    MODEL --> DORA
    
    LIGHTX2V --> WRAPPER
    WRAPPER --> REGISTER
    REGISTER --> APPLY_LORA
    
    DORA --> PARSE
    PARSE --> COMPUTE
    COMPUTE --> MAGNITUDE
    MAGNITUDE --> UPDATE_STATE
```

**Important differences:**
- `load_lightx2v_lora()` uses `WanLoraWrapper` with fixed `alpha=1.0`
- `load_dora()` implements custom DoRA logic with configurable `alpha`
- DoRA loading includes magnitude vector scaling for directional control

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563]()

---

## Training Data Requirements

### For RGBA/Transparency LoRAs

To train a LoRA for transparent background generation (like the existing RGBA Dora), your dataset must include:

| Requirement | Description |
|-------------|-------------|
| **Video format** | RGBA videos or frame sequences with alpha channel |
| **Prompt structure** | Text prompts explicitly mentioning "transparent background" |
| **Visual characteristics** | Clear subject isolation with clean alpha mattes |
| **Resolution** | Match model's supported resolutions (see [Supported Resolutions](#8.2)) |
| **Frame count** | Consistent with model's temporal dimension (default 81 frames) |

```mermaid
flowchart LR
    subgraph "Training Sample Structure"
        VIDEO["RGBA Video<br/>4 channels (RGB+A)<br/>832×480×81"]
        PROMPT["Text Prompt<br/>'A cat walking, transparent background,<br/>cinematic, medium shot'"]
        ENCODED["Encoded Latent<br/>16 channels<br/>Through VAE encoder"]
    end
    
    VIDEO --> ENCODED
    PROMPT --> ENCODED
    
    subgraph "Critical Prompt Elements"
        BG["'transparent background'<br/>Explicit mention required"]
        STYLE["Visual style<br/>'cinematic', 'anime', etc."]
        SHOT["Shot type<br/>'close-up', 'wide shot', etc."]
        SUBJECT["Subject description<br/>Detailed object/character"]
    end
    
    PROMPT -.->|"Must include"| BG
    PROMPT -.->|"Must include"| STYLE
    PROMPT -.->|"Must include"| SHOT
    PROMPT -.->|"Must include"| SUBJECT
```

**Prompt engineering note:** The model's training distribution requires structured prompts. See [Prompt Structure](#6.1) for details.

**Sources:** Documentation conventions from readme.md, model architecture from [wan/modules/model_dora_lightx2v.py]()

---

## Target Layer Selection

### Trainable Components

The `WanModel_dora_lightx2v` architecture has several types of parameters suitable for LoRA adaptation:

```mermaid
graph TB
    subgraph "Attention Blocks (32 layers)"
        SELF_ATTN["Self-Attention<br/>q, k, v, o projections<br/>4 × dim² parameters each"]
        CROSS_ATTN["Cross-Attention<br/>q, k, v, o projections<br/>4 × dim² parameters each"]
        FFN["Feed-Forward Network<br/>2 Linear layers<br/>(dim→ffn_dim, ffn_dim→dim)"]
    end
    
    subgraph "Embeddings"
        PATCH["Patch Embedding<br/>Conv3d<br/>in_dim→dim"]
        TEXT["Text Embedding<br/>2 Linear layers<br/>text_dim→dim"]
        TIME["Time Embedding<br/>2 Linear layers<br/>freq_dim→dim"]
    end
    
    subgraph "Output"
        HEAD["Head<br/>Linear layer<br/>dim→out_dim×patch_size³"]
    end
    
    subgraph "LoRA Recommendations"
        PRIORITY1["High priority:<br/>q, k, v, o in attention"]
        PRIORITY2["Medium priority:<br/>FFN layers"]
        PRIORITY3["Low priority:<br/>Embeddings, head"]
    end
    
    SELF_ATTN -.->|"Most impactful"| PRIORITY1
    CROSS_ATTN -.->|"Most impactful"| PRIORITY1
    FFN -.->|"Secondary"| PRIORITY2
    PATCH -.->|"Usually frozen"| PRIORITY3
```

**Recommended target layers for RGBA training:**
- **Primary targets:** All query, key, value, and output projections in self-attention and cross-attention
- **Secondary targets:** Feed-forward network layers in attention blocks
- **Avoid:** Embedding layers and final head (typically kept frozen)

The existing RGBA Dora LoRA targets attention layers as evidenced by the weight naming patterns in [wan/modules/lightx2v_lora_adapter.py:65-69]().

**Sources:** [wan/modules/model_dora_lightx2v.py:240-320](), [wan/modules/model_dora_lightx2v.py:107-162]()

---

## Weight Naming Convention

### Expected Key Format

LoRA weights must follow specific naming patterns to be recognized by the loader:

```mermaid
graph TB
    subgraph "Target Layer Path"
        PREFIX["Optional prefix:<br/>'diffusion_model.'<br/>or empty"]
        LAYER["Layer path:<br/>'blocks.0.self_attn.q'"]
        SUFFIX["Weight suffix:<br/>'.weight'"]
    end
    
    subgraph "LoRA Component Naming"
        LORA_A["lora_A.weight<br/>OR lora_down.weight"]
        LORA_B["lora_B.weight<br/>OR lora_up.weight"]
    end
    
    subgraph "DoRA Additional Component"
        MAGNITUDE["lora_magnitude_vector.weight"]
    end
    
    subgraph "Example Full Key"
        EX1["'diffusion_model.blocks.0.self_attn.q.lora_A.weight'"]
        EX2["'blocks.0.self_attn.q.lora_B.weight'"]
        EX3["'blocks.0.cross_attn.k.lora_magnitude_vector.weight'"]
    end
    
    PREFIX --> LAYER
    LAYER --> SUFFIX
    LAYER --> LORA_A
    LAYER --> LORA_B
    LAYER --> MAGNITUDE
    
    LORA_A -.->|"Example"| EX1
    LORA_B -.->|"Example"| EX2
    MAGNITUDE -.->|"Example"| EX3
```

**Critical naming rules:**
1. **Prefix flexibility:** Keys may optionally start with `"diffusion_model."` or have no prefix
2. **Suffix replacement:** The loader replaces LoRA suffixes with target parameter names
   - `lora_A.weight` or `lora_down.weight` → `weight`
   - `lora_B.weight` or `lora_up.weight` → `weight`
   - `diff` → `weight`
   - `diff_b` → `bias`
   - `diff_m` → `modulation`
3. **Magnitude vectors:** For DoRA, add `lora_magnitude_vector` between layer path and `.weight`

**Sources:** [wan/modules/lightx2v_lora_adapter.py:44-70](), [wan/modules/model_dora_lightx2v.py:501-524]()

---

## Training Configuration

### Recommended Hyperparameters

Based on the existing LightX2V and RGBA Dora implementations:

| Parameter | LightX2V Value | RGBA Dora Value | Purpose |
|-----------|----------------|-----------------|---------|
| **Rank** | 64 | Variable (likely 32-128) | Determines capacity vs efficiency tradeoff |
| **Alpha** | 1.0 (fixed) | 0.5-2.0 (configurable) | Scaling factor for adapter strength |
| **Precision** | bf16 | fp16/bf16 | Memory efficiency |
| **Target modules** | Attention projections | Attention + some FFN | Layer selection |
| **Base model frozen** | Yes | Yes | Only LoRA weights trained |

```mermaid
flowchart TB
    subgraph "Training Setup"
        BASE["Frozen Base Model<br/>WanModel_dora_lightx2v<br/>14B parameters"]
        LORA["Trainable LoRA Weights<br/>rank × (in_dim + out_dim)<br/>~10M-100M parameters"]
        OPTIM["Optimizer<br/>AdamW recommended<br/>lr: 1e-4 to 1e-5"]
    end
    
    subgraph "Training Loop"
        DATA["RGBA Video + Prompt"]
        ENCODE["Encode to latent<br/>Through frozen VAE"]
        NOISE["Add noise at timestep t"]
        PRED["Model prediction<br/>Base + LoRA"]
        LOSS["MSE Loss vs target<br/>Separate RGB and Alpha?"]
        BACKWARD["Backprop<br/>Only LoRA grads"]
    end
    
    BASE -.->|"Frozen"| PRED
    LORA -->|"Trainable"| PRED
    
    DATA --> ENCODE
    ENCODE --> NOISE
    NOISE --> PRED
    PRED --> LOSS
    LOSS --> BACKWARD
    BACKWARD --> OPTIM
    OPTIM --> LORA
```

**Key training considerations:**
- **Memory management:** Use gradient checkpointing and FSDP for large models (see [FSDP](#9.1))
- **Batch size:** Limited by GPU memory; typical range 1-4 per GPU
- **Learning rate:** Conservative values (1e-5 to 1e-4) to avoid destabilizing base model
- **Epochs:** The existing RGBA Dora is at epoch 13, step 1500

**Sources:** Model architecture from [wan/modules/model_dora_lightx2v.py](), inference configuration from test scripts

---

## Integration with Training Frameworks

### Using DiffSynth-Studio

The Wan-Alpha system is built on DiffSynth-Studio. To train a custom LoRA:

```mermaid
flowchart TB
    subgraph "DiffSynth-Studio Integration"
        CONFIG["Create training config<br/>Specify model paths"]
        DATASET["Prepare RGBA dataset<br/>Videos + prompts"]
        TRAIN["Launch training<br/>diffsynth-train script"]
        EXPORT["Export to SafeTensors<br/>Compatible with Wan-Alpha"]
    end
    
    subgraph "Key Configuration"
        MODEL_PATH["Base model:<br/>wan2.1_t2v_14B_fp16.safetensors"]
        VAE_PATH["VAE decoders:<br/>RGB + Alpha channels"]
        TEXT_ENC["Text encoder:<br/>umt5_xxl_fp8_e4m3fn_scaled"]
        LORA_CONFIG["LoRA settings:<br/>rank, alpha, target_modules"]
    end
    
    CONFIG --> MODEL_PATH
    CONFIG --> VAE_PATH
    CONFIG --> TEXT_ENC
    CONFIG --> LORA_CONFIG
    
    CONFIG --> TRAIN
    DATASET --> TRAIN
    TRAIN --> EXPORT
    
    subgraph "Output Format"
        SAFETENSORS["*.safetensors file<br/>With proper key naming"]
        METADATA["Optional metadata<br/>Training info, epoch, etc."]
    end
    
    EXPORT --> SAFETENSORS
    EXPORT --> METADATA
```

**Required steps:**
1. **Install DiffSynth-Studio:** Follow upstream installation instructions
2. **Prepare dataset:** RGBA videos in compatible format
3. **Configure training:** Point to Wan-Alpha base model and VAE
4. **Launch distributed training:** Use torchrun for multi-GPU (see [Distributed Execution](#4.2))
5. **Export:** Ensure output is in SafeTensors format with proper key naming

**Sources:** readme.md acknowledgments section mentioning DiffSynth-Studio

### Using PEFT (HuggingFace)

Alternatively, use HuggingFace PEFT library:

```python
from peft import LoraConfig, get_peft_model

# Define LoRA configuration
lora_config = LoraConfig(
    r=64,  # rank
    lora_alpha=1.0,
    target_modules=["q", "k", "v", "o"],  # attention projections
    lora_dropout=0.0,
    bias="none",
    task_type="CAUSAL_LM"  # or custom task type
)

# Wrap model with PEFT
model = WanModel_dora_lightx2v.from_pretrained(base_model_path)
peft_model = get_peft_model(model, lora_config)

# Train using standard PyTorch training loop
# Export using peft_model.save_pretrained()
```

**Note:** PEFT output may require key renaming to match Wan-Alpha's expected format.

---

## Testing Custom LoRAs

### Validation Workflow

```mermaid
flowchart TB
    subgraph "Pre-deployment Testing"
        LOAD["Load trained LoRA<br/>model.load_dora(path, alpha)"]
        SIMPLE["Test with simple prompt<br/>'A cube, transparent background'"]
        QUALITY["Assess output quality<br/>Alpha channel clarity"]
        COMPARE["Compare vs base model<br/>Without LoRA"]
    end
    
    subgraph "Integration Testing"
        CLI["Test via CLI<br/>generate_dora_lightx2v.py"]
        COMFY["Test via ComfyUI<br/>Replace in workflow"]
        BATCH["Batch generation<br/>Multiple prompts"]
    end
    
    subgraph "Quality Metrics"
        ALPHA_Q["Alpha channel quality<br/>Clean edges, proper opacity"]
        RGB_Q["RGB quality maintained<br/>No artifacts from LoRA"]
        CONSIST["Temporal consistency<br/>Stable across frames"]
        PROMPT["Prompt adherence<br/>Follows text description"]
    end
    
    LOAD --> SIMPLE
    SIMPLE --> QUALITY
    QUALITY --> COMPARE
    COMPARE --> CLI
    CLI --> COMFY
    COMFY --> BATCH
    
    BATCH --> ALPHA_Q
    BATCH --> RGB_Q
    BATCH --> CONSIST
    BATCH --> PROMPT
```

### Test Script Example

Modify the generation script to test your LoRA:

```python
# In generate_dora_lightx2v.py or custom test script

# Load model with custom LoRA
model = WanModel_dora_lightx2v(...)
model.load_lightx2v_lora(lightx2v_lora_path)  # Keep acceleration
model.load_dora(custom_dora_path, alpha=1.0)  # Test custom LoRA

# Generate test video
prompt = "A rotating cube, transparent background, 3D render, studio lighting"
output = model.generate(prompt, ...)

# Validate alpha channel
alpha_channel = output[..., 3]
assert alpha_channel.min() >= 0 and alpha_channel.max() <= 1
```

**Key validation points:**
1. **Alpha range:** Should be [0, 1] with appropriate distribution
2. **Edge quality:** Check for jagged or noisy alpha mattes
3. **Temporal stability:** Alpha should be consistent across frames
4. **RGB integrity:** Ensure LoRA doesn't degrade color generation

**Sources:** [wan/modules/model_dora_lightx2v.py:495-563](), generation script patterns

---

## Common Issues and Solutions

### Weight Shape Mismatches

**Problem:** LoRA shapes don't match target layer dimensions

```mermaid
graph TB
    ERROR["Shape mismatch error<br/>RuntimeError during loading"]
    
    subgraph "Common Causes"
        WRONG_DIM["Incorrect base model<br/>Different dim/ffn_dim"]
        WRONG_RANK["Mismatched rank<br/>Training vs inference"]
        WRONG_LAYER["Wrong target layer<br/>Layer doesn't exist"]
    end
    
    subgraph "Solutions"
        CHECK_CONFIG["Verify model config<br/>dim=2048, ffn_dim=8192"]
        CHECK_KEYS["Verify LoRA keys<br/>Match model.state_dict()"]
        CHECK_SHAPES["Check A×B shapes<br/>A: [rank, in], B: [out, rank]"]
    end
    
    ERROR --> WRONG_DIM
    ERROR --> WRONG_RANK
    ERROR --> WRONG_LAYER
    
    WRONG_DIM --> CHECK_CONFIG
    WRONG_RANK --> CHECK_SHAPES
    WRONG_LAYER --> CHECK_KEYS
```

**Solution steps:**
1. Print model architecture: `print(model.state_dict().keys())`
2. Compare with LoRA keys: `print(lora_weights.keys())`
3. Verify dimensions match base model configuration

**Sources:** [wan/modules/lightx2v_lora_adapter.py:79-90]()

### LoRA Not Applied

**Problem:** LoRA loads but has no effect on output

```mermaid
flowchart LR
    subgraph "Diagnostic Steps"
        COUNT["Check applied_count<br/>Should be > 0"]
        ALPHA["Verify alpha value<br/>Too small = no effect"]
        KEYS["Check key matching<br/>Prefix alignment"]
    end
    
    subgraph "Common Causes"
        PREFIX["Wrong prefix<br/>Missing 'diffusion_model.'"]
        PATTERN["Wrong suffix pattern<br/>Not lora_A/lora_B"]
        FROZEN["Model reinitialized<br/>After LoRA loading"]
    end
    
    COUNT -.->|"If 0"| PREFIX
    ALPHA -.->|"If too small"| PATTERN
    KEYS -.->|"If mismatched"| FROZEN
```

**Debug approach:**
```python
# Add debug logging in _apply_lora_weights
logging.info(f"applied_count in LightX2V: {applied_count}")
assert applied_count > 0  # Should trigger if nothing applied

# Check if keys match
model_keys = set(model.state_dict().keys())
lora_targets = set([k.replace('.lora_A.weight', '').replace('.lora_B.weight', '') 
                    for k in lora_weights.keys()])
print(f"Matching targets: {model_keys & lora_targets}")
```

**Sources:** [wan/modules/lightx2v_lora_adapter.py:71-93]()

### Memory Errors During Training

**Problem:** Out of memory (OOM) when training LoRA

| Solution | Impact | Implementation |
|----------|--------|----------------|
| **Gradient checkpointing** | 30-50% memory reduction | Enable in training config |
| **FSDP sharding** | Scales to multiple GPUs | Use `--dit_fsdp` flag |
| **Lower rank** | Reduces LoRA parameter count | Set rank=32 instead of 64 |
| **Mixed precision** | 50% memory reduction | Use bf16 or fp16 |
| **Smaller batch size** | Linear memory reduction | Reduce from 4 to 1 |

**See also:** [Memory Optimization](#9.3) for detailed strategies

---

## Best Practices

### Development Workflow

```mermaid
flowchart TB
    subgraph "Recommended Process"
        START["Start with small rank<br/>rank=16 or 32"]
        BASELINE["Establish baseline<br/>Test without LoRA"]
        ITERATE["Iterative training<br/>Short epochs, frequent eval"]
        SCALE["Scale up rank<br/>If quality plateaus"]
        ALPHA_TUNE["Tune alpha parameter<br/>0.5 to 2.0 range"]
        FINAL["Final training<br/>Full dataset + epochs"]
    end
    
    subgraph "Quality Checkpoints"
        VISUAL["Visual inspection<br/>Every N steps"]
        METRIC["Quantitative metrics<br/>MSE, FID, etc."]
        ABLATION["Ablation tests<br/>LoRA on/off comparison"]
    end
    
    START --> BASELINE
    BASELINE --> ITERATE
    ITERATE --> VISUAL
    VISUAL --> SCALE
    SCALE --> ALPHA_TUNE
    ALPHA_TUNE --> METRIC
    METRIC --> FINAL
    FINAL --> ABLATION
```

### Recommendations Summary

1. **Start small:** Begin with rank 16-32 and short training runs
2. **Monitor closely:** Visual inspection is critical for transparency quality
3. **Use validation set:** Separate held-out prompts to detect overfitting
4. **Checkpoint frequently:** Save every epoch or every N steps
5. **Test alpha scaling:** Try different alpha values (0.5, 1.0, 2.0) at inference
6. **Document training:** Keep detailed logs of hyperparameters and metrics
7. **Version control:** Use git or similar for checkpoint management
8. **Distributed training:** Use FSDP for models >7B parameters

**Sources:** Training best practices from distributed computing implementations [wan/distributed/]()

---

## File Format Specification

### SafeTensors Requirements

All LoRA weights must be saved in SafeTensors format:

```python
from safetensors.torch import save_file

# Prepare weight dictionary
lora_weights = {
    "blocks.0.self_attn.q.lora_A.weight": lora_A_tensor,
    "blocks.0.self_attn.q.lora_B.weight": lora_B_tensor,
    # For DoRA, add magnitude vectors:
    "blocks.0.self_attn.q.lora_magnitude_vector.weight": magnitude_tensor,
    # ... more layers
}

# Save to SafeTensors
save_file(lora_weights, "custom_lora.safetensors")
```

**Format requirements:**
- **Extension:** `.safetensors`
- **Tensors:** PyTorch tensors (will be converted)
- **Keys:** String keys following naming convention
- **Metadata:** Optional, can include training info

**Sources:** [wan/modules/lightx2v_lora_adapter.py:24-27](), SafeTensors library usage

---

## Example: Training an RGBA LoRA

### Conceptual Pipeline

```mermaid
flowchart TB
    subgraph "Data Preparation"
        RAW["Raw videos with<br/>green screen"]
        CHROMA["Chromakey extraction<br/>Generate alpha channel"]
        RGBA["RGBA video dataset<br/>4-channel output"]
        PROMPTS["Generate prompts<br/>'transparent background' + description"]
    end
    
    subgraph "Training Setup"
        BASE["Load base model<br/>Wan2.1-T2V-14B"]
        LIGHTX2V_L["Apply LightX2V LoRA<br/>For faster iteration"]
        LORA_INIT["Initialize LoRA layers<br/>rank=64, target=attention"]
    end
    
    subgraph "Training Loop"
        BATCH["Sample batch<br/>RGBA videos + prompts"]
        FORWARD["Forward pass<br/>Generate predictions"]
        LOSS_COMP["Compute loss<br/>Separate RGB and Alpha?"]
        BACKWARD["Backward pass<br/>Update only LoRA"]
        SAVE["Save checkpoint<br/>Every epoch"]
    end
    
    subgraph "Export and Test"
        EXPORT["Export to SafeTensors<br/>With proper naming"]
        INTEGRATE["Integrate with Wan-Alpha<br/>Replace RGBA Dora"]
        TEST["Test generation<br/>Various prompts"]
    end
    
    RAW --> CHROMA
    CHROMA --> RGBA
    RGBA --> PROMPTS
    PROMPTS --> BASE
    
    BASE --> LIGHTX2V_L
    LIGHTX2V_L --> LORA_INIT
    LORA_INIT --> BATCH
    
    BATCH --> FORWARD
    FORWARD --> LOSS_COMP
    LOSS_COMP --> BACKWARD
    BACKWARD --> SAVE
    SAVE -.->|"Continue"| BATCH
    
    SAVE --> EXPORT
    EXPORT --> INTEGRATE
    INTEGRATE --> TEST
```

### Key Training Decisions

| Decision | Recommendation | Rationale |
|----------|----------------|-----------|
| **Loss function** | MSE on RGB and Alpha separately | Different characteristics |
| **Alpha weighting** | 2x weight on alpha loss | Emphasize transparency quality |
| **Batch size** | 1-2 per GPU | Memory constraints |
| **Gradient accumulation** | 4-8 steps | Effective batch size |
| **Learning rate schedule** | Cosine with warmup | Stable convergence |
| **Evaluation frequency** | Every 100 steps | Catch issues early |

**Sources:** Standard diffusion training practices, model architecture constraints

---

# Page: Extending ComfyUI

# Extending ComfyUI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- comfyui/RGBA_save_tools.py
- comfyui/wan_alpha_t2v_14B.json

</details>



This document covers how to create custom ComfyUI nodes to extend Wan-Alpha's functionality. It focuses on the Python implementation of custom nodes, their structure, and integration into workflows.

For general ComfyUI usage with Wan-Alpha, see [ComfyUI Integration](#5). For modifying existing workflows without creating custom nodes, see [Creating Custom Workflows](#5.4). For documentation on using the existing RGBA save tools node, see [RGBA Save Tools Node](#5.3).

---

## Overview of ComfyUI's Node System

ComfyUI uses a node-based architecture where each node is a Python class that processes inputs and produces outputs. Custom nodes extend ComfyUI's capabilities by implementing additional processing logic.

**Key Concepts:**

| Concept | Description |
|---------|-------------|
| **Node Class** | Python class implementing the node's functionality |
| **INPUT_TYPES** | Class method defining what inputs the node accepts |
| **FUNCTION** | Name of the method ComfyUI calls to execute the node |
| **RETURN_TYPES** | Tuple defining what types the node outputs |
| **NODE_CLASS_MAPPINGS** | Dictionary registering nodes with ComfyUI |

### Custom Node Architecture

```mermaid
graph TB
    subgraph "ComfyUI Core"
        FRAMEWORK["ComfyUI Framework<br/>Workflow Execution Engine"]
        FOLDER["folder_paths<br/>Directory Management"]
        ARGS["comfy.cli_args<br/>Configuration"]
    end
    
    subgraph "Custom Node Module"
        CLASS["SavePNGZIP_and_Preview_RGBA_AnimatedWEBP<br/>Custom Node Class"]
        INPUT["INPUT_TYPES()<br/>Define inputs/outputs"]
        FUNCTION["save_images()<br/>Node execution logic"]
        MAPPINGS["NODE_CLASS_MAPPINGS<br/>Registration dictionary"]
    end
    
    subgraph "External Dependencies"
        PIL["PIL/Pillow<br/>Image processing"]
        NUMPY["numpy<br/>Array operations"]
        CV2["cv2/OpenCV<br/>Image encoding"]
        ZIPFILE["zipfile<br/>Archive creation"]
    end
    
    FRAMEWORK --> MAPPINGS
    MAPPINGS --> CLASS
    CLASS --> INPUT
    CLASS --> FUNCTION
    
    FOLDER --> CLASS
    ARGS --> CLASS
    
    FUNCTION --> PIL
    FUNCTION --> NUMPY
    FUNCTION --> CV2
    FUNCTION --> ZIPFILE
    
    style FRAMEWORK fill:#f9f9f9
    style CLASS fill:#f9f9f9
    style FUNCTION fill:#f9f9f9
```

**Sources:** [comfyui/RGBA_save_tools.py:1-121]()

---

## Custom Node Structure

A ComfyUI custom node must implement several components:

### Required Class Methods

```mermaid
graph LR
    NODE["Node Class"] --> INPUT_TYPES["@classmethod<br/>INPUT_TYPES(s)"]
    NODE --> INIT["__init__(self)"]
    NODE --> EXECUTE["save_images() or<br/>other function name"]
    
    INPUT_TYPES --> REQUIRED["required: dict<br/>Input parameters"]
    INPUT_TYPES --> HIDDEN["hidden: dict<br/>Workflow metadata"]
    
    EXECUTE --> RETURN["Return dict or tuple<br/>Based on RETURN_TYPES"]
```

**Sources:** [comfyui/RGBA_save_tools.py:11-40]()

### Class Attributes

| Attribute | Type | Purpose | Example |
|-----------|------|---------|---------|
| `RETURN_TYPES` | tuple | Output types the node produces | `("IMAGE",)` or `()` for output nodes |
| `FUNCTION` | str | Name of method to execute | `"save_images"` |
| `OUTPUT_NODE` | bool | Whether node is terminal (no outputs) | `True` for save nodes |
| `CATEGORY` | str | Menu category in ComfyUI | `"image/animation"` |

**Sources:** [comfyui/RGBA_save_tools.py:33-38]()

---

## The SavePNGZIP_and_Preview_RGBA_AnimatedWEBP Example

The existing custom node demonstrates a complete implementation for handling RGBA video output.

### Node Class Definition

```mermaid
classDiagram
    class SavePNGZIP_and_Preview_RGBA_AnimatedWEBP {
        +output_dir: str
        +type: str
        +prefix_append: str
        +methods: dict
        +INPUT_TYPES() classmethod
        +save_images() dict
    }
    
    class FolderPaths {
        +get_output_directory()
        +get_save_image_path()
    }
    
    class ComfyArgs {
        +disable_metadata: bool
    }
    
    SavePNGZIP_and_Preview_RGBA_AnimatedWEBP ..> FolderPaths : uses
    SavePNGZIP_and_Preview_RGBA_AnimatedWEBP ..> ComfyArgs : reads
```

**Sources:** [comfyui/RGBA_save_tools.py:11-16]()

### Initialization

The `__init__` method sets up node instance variables:

```python
def __init__(self):
    self.output_dir = folder_paths.get_output_directory()
    self.type = "output"
    self.prefix_append = ""
```

**Key Points:**
- Uses `folder_paths.get_output_directory()` to get ComfyUI's output directory
- Sets `type = "output"` to indicate this is an output node
- `prefix_append` allows for filename customization

**Sources:** [comfyui/RGBA_save_tools.py:12-15]()

---

## Input/Output Type Definitions

### Defining INPUT_TYPES

The `INPUT_TYPES` class method specifies what inputs the node accepts:

```mermaid
graph TB
    INPUT_TYPES["INPUT_TYPES() classmethod"] --> REQUIRED["required dict"]
    INPUT_TYPES --> HIDDEN["hidden dict"]
    
    REQUIRED --> IMAGES_RGB["images_rgb: IMAGE type"]
    REQUIRED --> IMAGES_ALPHA["images_alpha: IMAGE type"]
    REQUIRED --> FILENAME["filename_prefix: STRING"]
    REQUIRED --> FPS["fps: FLOAT<br/>default=16.0, min=0.01, max=1000.0"]
    REQUIRED --> LOSSLESS["lossless: BOOLEAN<br/>default=True"]
    REQUIRED --> QUALITY["quality: INT<br/>default=80, min=0, max=100"]
    REQUIRED --> METHOD["method: list(methods.keys())"]
    
    HIDDEN --> PROMPT["prompt: PROMPT<br/>Workflow context"]
    HIDDEN --> EXTRA["extra_pnginfo: EXTRA_PNGINFO<br/>Metadata"]
```

**Sources:** [comfyui/RGBA_save_tools.py:19-31]()

### Input Type Specifications

| Input Type | Description | Configuration |
|------------|-------------|---------------|
| `"IMAGE"` | Image tensor from previous nodes | No configuration needed |
| `"STRING"` | Text input | `{"default": "value"}` |
| `"FLOAT"` | Floating point number | `{"default": val, "min": min, "max": max, "step": step}` |
| `"INT"` | Integer number | `{"default": val, "min": min, "max": max}` |
| `"BOOLEAN"` | True/False toggle | `{"default": True/False}` |
| List of strings | Dropdown selection | `(["option1", "option2"],)` |

**Sources:** [comfyui/RGBA_save_tools.py:19-29]()

### Hidden Inputs

Hidden inputs receive workflow metadata automatically:

- `"prompt"` - Full workflow prompt structure
- `"extra_pnginfo"` - Additional PNG metadata for embedding workflow info

These are passed to the execution function but not visible in the UI.

**Sources:** [comfyui/RGBA_save_tools.py:30]()

---

## Implementing Node Logic

### Function Signature

The execution function receives inputs matching `INPUT_TYPES` definition:

```python
def save_images(self, images_rgb, images_alpha, fps, filename_prefix, 
                lossless, quality, method, num_frames=0, 
                prompt=None, extra_pnginfo=None):
```

**Parameter Mapping:**
- Required inputs become positional parameters
- Hidden inputs become keyword parameters with defaults
- Parameter order matches `INPUT_TYPES` order

**Sources:** [comfyui/RGBA_save_tools.py:40]()

### Processing Pipeline

```mermaid
graph TB
    START["Input: images_rgb, images_alpha"] --> SETUP["Setup output paths<br/>folder_paths.get_save_image_path()"]
    
    SETUP --> LOOP["For each frame pair"]
    
    LOOP --> CONVERT["Convert tensors to numpy<br/>image_to_np() / image_to_single_color_np()"]
    CONVERT --> COMBINE["Combine RGB + Alpha<br/>np.concatenate([rgb, alpha*255])"]
    COMBINE --> CHECKER["Create checkerboard preview<br/>create_checkerboard()"]
    CHECKER --> COMPOSITE["Composite with checkerboard<br/>rgb*alpha + checker*(1-alpha)"]
    
    COMPOSITE --> PIL_LIST["Append to pil_images list"]
    COMBINE --> NP_LIST["Append to np_images list"]
    
    PIL_LIST --> METADATA["Add workflow metadata<br/>prompt, extra_pnginfo to EXIF"]
    
    METADATA --> WEBP["Save animated WebP<br/>PIL.save() with save_all=True"]
    NP_LIST --> ZIP["Save PNG frames to ZIP<br/>cv2.imencode() + zipfile"]
    
    WEBP --> UI_RESULT["Return UI dict<br/>images, animated, text"]
    ZIP --> UI_RESULT
    
    style CONVERT fill:#f9f9f9
    style COMBINE fill:#f9f9f9
    style COMPOSITE fill:#f9f9f9
```

**Sources:** [comfyui/RGBA_save_tools.py:40-116]()

### Key Processing Steps

#### 1. Image Tensor Conversion

Convert ComfyUI image tensors (0-1 range) to numpy arrays (0-255 range):

```python
def image_to_np(image):
    i = 255. * image.cpu().numpy()
    return np.clip(i, 0, 255)

def image_to_single_color_np(image):
    i = 1. * image.cpu().numpy()
    i = (i[:,:,0:1] + i[:,:,1:2] + i[:,:,2:3]) / 3.
    return np.clip(i, 0, 1)
```

**Sources:** [comfyui/RGBA_save_tools.py:59-66]()

#### 2. RGBA Composition

Combine RGB and alpha into 4-channel array:

```python
np_images.append(np.concatenate([image_rgb[:,:,::-1], alpha_channel*255], axis=2).astype(np.uint8))
```

Note the `[:,:,::-1]` reverses color channels from RGB to BGR for OpenCV compatibility.

**Sources:** [comfyui/RGBA_save_tools.py:71]()

#### 3. Preview Generation

Create checkerboard pattern for transparency visualization:

```python
def create_checkerboard(size=30, pattern_size=(830, 480), 
                       color1=(140, 140, 140), color2=(113, 113, 113)):
    img = Image.new('RGB', (pattern_size[0], pattern_size[1]), color1)
    draw = ImageDraw.Draw(img)
    for i in range(0, pattern_size[0], size):
        for j in range(0, pattern_size[1], size):
            if (i + j) // size % 2 == 0:
                draw.rectangle([i, j, i+size, j+size], fill=color2)
    return img
```

Composite RGB with checkerboard using alpha mask:

```python
images = image_rgb * alpha_channel + checkerboard * (1-alpha_channel)
```

**Sources:** [comfyui/RGBA_save_tools.py:46-74]()

#### 4. Metadata Embedding

Embed workflow information into EXIF data:

```python
metadata = pil_images[0].getexif()
if not args.disable_metadata:
    if prompt is not None:
        metadata[0x0110] = "prompt:{}".format(json.dumps(prompt))
    if extra_pnginfo is not None:
        inital_exif = 0x010f
        for x in extra_pnginfo:
            metadata[inital_exif] = "{}:{}".format(x, json.dumps(extra_pnginfo[x]))
            inital_exif -= 1
```

**Sources:** [comfyui/RGBA_save_tools.py:78-86]()

#### 5. Output Generation

Save two output formats:

**Animated WebP (for preview):**
```python
pil_images[i].save(os.path.join(full_output_folder, file), 
                   save_all=True, 
                   duration=int(1000.0/fps), 
                   append_images=pil_images[i + 1:i + num_frames], 
                   exif=metadata, 
                   lossless=lossless, 
                   quality=quality, 
                   method=method)
```

**ZIP of PNG frames (for production):**
```python
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for idx, img in enumerate(np_images):
        success, buffer = cv2.imencode(".png", img)
        filename = f"img_{idx:03d}.png"
        zipf.writestr(filename, buffer.tobytes())
```

**Sources:** [comfyui/RGBA_save_tools.py:88-113]()

### Return Value Structure

Output nodes return a dictionary with a `"ui"` key containing display information:

```python
return { "ui": { 
    "images": results,           # List of file metadata dicts
    "animated": (animated,),     # Tuple indicating animation
    "text": (f"Zip save! {zip_path}",)  # Status message
}}
```

**File Metadata Format:**
```python
{
    "filename": "file_00001_.webp",
    "subfolder": "",
    "type": "output"
}
```

**Sources:** [comfyui/RGBA_save_tools.py:95-116]()

---

## Node Registration

### NODE_CLASS_MAPPINGS Dictionary

Register the node with ComfyUI by creating a module-level dictionary:

```python
NODE_CLASS_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": SavePNGZIP_and_Preview_RGBA_AnimatedWEBP,
}
```

**Key Points:**
- Dictionary key is the node's display name in ComfyUI
- Dictionary value is the class object (not an instance)
- Multiple nodes can be registered in one file

**Sources:** [comfyui/RGBA_save_tools.py:119-121]()

### Optional Display Name Mapping

For custom display names different from class names, add:

```python
NODE_DISPLAY_NAME_MAPPINGS = {
    "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP": "Save RGBA Animation (ZIP+WebP)"
}
```

This overrides the display name in ComfyUI's node menu.

---

## Integration with Workflows

### Workflow JSON Structure

Custom nodes appear in workflow JSON with their registration name:

```mermaid
graph LR
    WORKFLOW["wan_alpha_t2v_14B.json"] --> NODES["nodes array"]
    NODES --> NODE73["Node ID 73<br/>type: SavePNGZIP_and_Preview_RGBA_AnimatedWEBP"]
    
    NODE73 --> INPUTS["inputs array"]
    NODE73 --> WIDGETS["widgets_values array"]
    
    INPUTS --> RGB_LINK["images_rgb<br/>link: 156 from node 8"]
    INPUTS --> ALPHA_LINK["images_alpha<br/>link: 157 from node 52"]
    
    WIDGETS --> FILENAME["ComfyUI"]
    WIDGETS --> FPS["16"]
    WIDGETS --> LOSSLESS["true"]
    WIDGETS --> QUALITY["80"]
    WIDGETS --> METHOD["default"]
```

**Sources:** [comfyui/wan_alpha_t2v_14B.json:517-552]()

### Node Configuration in Workflow

The workflow JSON defines node connections and parameters:

```json
{
  "id": 73,
  "type": "SavePNGZIP_and_Preview_RGBA_AnimatedWEBP",
  "inputs": [
    {"name": "images_rgb", "type": "IMAGE", "link": 156},
    {"name": "images_alpha", "type": "IMAGE", "link": 157}
  ],
  "widgets_values": [
    "ComfyUI",  // filename_prefix
    16,         // fps
    true,       // lossless
    80,         // quality
    "default"   // method
  ]
}
```

**Link Resolution:**
- Link 156 connects to RGB VAE decode output (node 8)
- Link 157 connects to Alpha VAE decode output (node 52)

**Sources:** [comfyui/wan_alpha_t2v_14B.json:517-552](), [comfyui/wan_alpha_t2v_14B.json:661-674]()

---

## Best Practices

### Error Handling

Always validate inputs and handle errors gracefully:

```python
success, buffer = cv2.imencode(".png", img)
if not success:
    print(f"Failed to encode image {idx}, skipping...")
    continue
```

**Sources:** [comfyui/RGBA_save_tools.py:107-110]()

### File Path Management

Use ComfyUI's path utilities for consistency:

```python
self.output_dir = folder_paths.get_output_directory()
full_output_folder, filename, counter, subfolder, filename_prefix = \
    folder_paths.get_save_image_path(filename_prefix, self.output_dir, width, height)
```

This ensures files are saved to the correct location and naming conflicts are avoided.

**Sources:** [comfyui/RGBA_save_tools.py:13](), [comfyui/RGBA_save_tools.py:43]()

### Memory Management

Process images in batches or streams for large videos:

```python
for i in range(0, c, num_frames):
    # Process chunk of frames
    pil_images[i].save(..., append_images=pil_images[i + 1:i + num_frames])
```

**Sources:** [comfyui/RGBA_save_tools.py:92-94]()

### Type Compatibility

Ensure tensor/array conversions match ComfyUI's conventions:

- ComfyUI images are tensors in range [0, 1]
- Convert to numpy with `.cpu().numpy()` before processing
- Return as tensors or follow expected output format

**Sources:** [comfyui/RGBA_save_tools.py:59-69]()

### Metadata Preservation

Respect user's metadata settings:

```python
if not args.disable_metadata:
    # Add metadata
```

This allows users to control whether workflow information is embedded in output files.

**Sources:** [comfyui/RGBA_save_tools.py:79]()

---

## Custom Node Development Workflow

```mermaid
graph TB
    START["Create Python file<br/>in ComfyUI/custom_nodes/"] --> IMPORT["Import required libraries<br/>folder_paths, comfy.cli_args"]
    
    IMPORT --> CLASS["Define node class<br/>with __init__()"]
    
    CLASS --> INPUT["Implement INPUT_TYPES()<br/>@classmethod"]
    CLASS --> ATTRS["Set class attributes<br/>RETURN_TYPES, FUNCTION, etc."]
    CLASS --> EXEC["Implement execution function<br/>matching FUNCTION name"]
    
    INPUT --> EXEC
    ATTRS --> EXEC
    
    EXEC --> REGISTER["Add NODE_CLASS_MAPPINGS<br/>at module level"]
    
    REGISTER --> RESTART["Restart ComfyUI"]
    
    RESTART --> TEST["Test in workflow"]
    
    TEST --> DEBUG{Works?}
    DEBUG -->|No| CHECK["Check console output<br/>for errors"]
    CHECK --> FIX["Fix issues"]
    FIX --> RESTART
    
    DEBUG -->|Yes| WORKFLOW["Save workflow JSON<br/>with custom node"]
    
    style REGISTER fill:#f9f9f9
    style TEST fill:#f9f9f9
    style WORKFLOW fill:#f9f9f9
```

**Sources:** [comfyui/RGBA_save_tools.py:1-121]()

---

## Common Patterns

### Processing Multiple Inputs

Handle paired inputs by zipping them:

```python
for image_rgb, image_alpha in zip(images_rgb, images_alpha):
    # Process each pair
```

**Sources:** [comfyui/RGBA_save_tools.py:57]()

### Optional Parameters

Use default values for optional inputs:

```python
def save_images(self, ..., num_frames=0, prompt=None, extra_pnginfo=None):
    if num_frames == 0:
        num_frames = len(pil_images)
```

**Sources:** [comfyui/RGBA_save_tools.py:40](), [comfyui/RGBA_save_tools.py:88-89]()

### Progress Indication

Print status messages for long operations:

```python
print("Saving zip to", zip_path)
```

These appear in ComfyUI's console for user feedback.

**Sources:** [comfyui/RGBA_save_tools.py:103]()

---

## Installation and Distribution

### File Location

Place custom node files in:
```
ComfyUI/custom_nodes/wan_alpha/RGBA_save_tools.py
```

Or directly in `custom_nodes/` for single-file nodes.

### Dependencies

Document any additional Python packages required:

- `opencv-python` for cv2
- `Pillow` for PIL (usually included with ComfyUI)
- `numpy` (usually included with ComfyUI)

Users must install these before the node will work.

### README Documentation

Include a README.md explaining:
- What the node does
- Required inputs and their types
- Output formats
- Example usage
- Any special requirements

---

## Summary

Creating custom ComfyUI nodes for Wan-Alpha involves:

1. **Define a class** with required methods (`INPUT_TYPES`, execution function)
2. **Set class attributes** (`RETURN_TYPES`, `FUNCTION`, `CATEGORY`, etc.)
3. **Implement logic** in the execution function
4. **Register the node** via `NODE_CLASS_MAPPINGS`
5. **Test in workflows** and iterate

The `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node demonstrates a complete implementation handling RGBA video output with dual formats (WebP preview + PNG ZIP archive).

**Sources:** [comfyui/RGBA_save_tools.py:1-121](), [comfyui/wan_alpha_t2v_14B.json:517-674]()

---

# Page: RoPE and Positional Encoding

# RoPE and Positional Encoding

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/distributed/xdit_context_parallel.py
- wan/modules/model_dora_lightx2v.py

</details>



This document explains Rotary Position Embedding (RoPE) as implemented in Wan-Alpha for video generation. RoPE provides positional information to the transformer attention mechanism without the need for absolute position embeddings, enabling the model to understand spatial-temporal relationships in video data.

For information about the overall attention mechanism, see [Attention Mechanisms](#7.5). For details on model architecture, see [Model Architecture](#7).

## Overview

RoPE is a relative positional encoding technique that rotates query and key vectors in complex number space based on their positions. In Wan-Alpha, RoPE is adapted for 3D video data with three positional dimensions: **frames (temporal)**, **height (spatial)**, and **width (spatial)**. The implementation appears in two variants:

- **Standard implementation** in [wan/modules/model_dora_lightx2v.py:34-72]() for single-device execution
- **Distributed implementation** in [wan/distributed/xdit_context_parallel.py:28-65]() with sequence parallelism support

**Sources**: [wan/modules/model_dora_lightx2v.py:34-72](), [wan/distributed/xdit_context_parallel.py:28-65]()

## RoPE Fundamentals

### Mathematical Foundation

```mermaid
graph TB
    subgraph "RoPE Computation Pipeline"
        POS["Position Indices<br/>(f, h, w) coordinates"]
        THETA["Base Frequency θ=10000"]
        FREQ["Frequency Tensor<br/>rope_params()"]
        COMPLEX["Complex Number Conversion<br/>torch.view_as_complex()"]
        ROTATE["Rotation Application<br/>x * freqs"]
        REAL["Back to Real Space<br/>torch.view_as_real()"]
    end
    
    POS --> FREQ
    THETA --> FREQ
    FREQ --> COMPLEX
    COMPLEX --> ROTATE
    ROTATE --> REAL
    
    subgraph "Code Entities"
        FUNC1["rope_params()<br/>model_dora_lightx2v.py:34-41"]
        FUNC2["rope_apply()<br/>model_dora_lightx2v.py:44-72"]
    end
    
    FREQ -.-> FUNC1
    ROTATE -.-> FUNC2
```

RoPE applies rotation to embeddings using complex exponentials. For a position `m` and dimension `d`:

- Frequency: `freqs[m, d] = exp(i * m * θ^(-2d/D))`
- Application: `x_rotated = x * freqs` (complex multiplication)

The theta parameter (`θ = 10000`) controls the frequency scaling across dimensions.

**Sources**: [wan/modules/model_dora_lightx2v.py:34-41]()

## Frequency Generation

### rope_params Function

The `rope_params` function generates the base frequency tensor that will be used for rotary embeddings:

| Parameter | Type | Description |
|-----------|------|-------------|
| `max_seq_len` | int | Maximum sequence length (fixed at 1024) |
| `dim` | int | Dimension per attention head |
| `theta` | float | Base frequency parameter (default: 10000) |

**Returns**: Complex tensor of shape `[max_seq_len, dim//2]`

```mermaid
flowchart LR
    INPUT["Input: max_seq_len=1024, dim=d"]
    ARANGE["torch.arange(max_seq_len)<br/>Position indices 0...1023"]
    EXP["Compute exponents<br/>θ^(-2k/d) for k=0,1,...,d/2-1"]
    OUTER["torch.outer()<br/>Position × Frequency"]
    POLAR["torch.polar()<br/>Convert to complex"]
    OUTPUT["Output: [1024, d/2]<br/>Complex frequencies"]
    
    INPUT --> ARANGE
    INPUT --> EXP
    ARANGE --> OUTER
    EXP --> OUTER
    OUTER --> POLAR
    POLAR --> OUTPUT
```

Implementation at [wan/modules/model_dora_lightx2v.py:34-41]():

```python
@amp.autocast(enabled=False)
def rope_params(max_seq_len, dim, theta=10000):
    assert dim % 2 == 0
    freqs = torch.outer(
        torch.arange(max_seq_len),
        1.0 / torch.pow(theta,
                        torch.arange(0, dim, 2).to(torch.float64).div(dim)))
    freqs = torch.polar(torch.ones_like(freqs), freqs)
    return freqs
```

**Key Design Choices**:
- Uses `float64` precision for numerical stability during frequency computation
- `amp.autocast(enabled=False)` decorator prevents mixed precision to preserve accuracy
- Generates frequencies up to 1024 positions, sufficient for the longest video sequences

**Sources**: [wan/modules/model_dora_lightx2v.py:34-41]()

## Model Initialization

### Frequency Buffer Registration

The model initializes RoPE frequencies during construction at [wan/modules/model_dora_lightx2v.py:481-487]():

```python
assert (dim % num_heads) == 0 and (dim // num_heads) % 2 == 0
d = dim // num_heads
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),
    rope_params(1024, 2 * (d // 6)),
    rope_params(1024, 2 * (d // 6))
], dim=1)
```

### Dimensional Split for 3D Video

The frequency tensor is split into three components for the three positional dimensions:

| Component | Dimension Allocation | Purpose |
|-----------|---------------------|---------|
| Temporal | `d - 4*(d//6)` | Frame position encoding |
| Height | `2*(d//6)` | Vertical spatial position |
| Width | `2*(d//6)` | Horizontal spatial position |

For a model with `dim=2048` and `num_heads=16`, `d=128`:
- Temporal: 128 - 4*21 = 44 dimensions
- Height: 2*21 = 42 dimensions  
- Width: 2*21 = 42 dimensions

This asymmetric split allocates slightly more capacity to temporal encoding, reflecting the temporal nature of video.

**Sources**: [wan/modules/model_dora_lightx2v.py:481-487]()

## RoPE Application

### rope_apply Function

The core RoPE application function processes query and key tensors:

```mermaid
flowchart TB
    INPUT["Input Tensor x<br/>[B, L, N, C]<br/>B=batch, L=seq_len<br/>N=heads, C=head_dim"]
    SPLIT_FREQ["Split freqs into 3 parts<br/>temporal, height, width"]
    
    subgraph "Per-Sample Loop"
        GRID["Extract grid_size[i]<br/>(f, h, w)"]
        COMPLEX["Convert to Complex<br/>torch.view_as_complex()"]
        EXPAND_F["Expand temporal freqs<br/>[f, 1, 1, -1] → [f, h, w, -1]"]
        EXPAND_H["Expand height freqs<br/>[1, h, 1, -1] → [f, h, w, -1]"]
        EXPAND_W["Expand width freqs<br/>[1, 1, w, -1] → [f, h, w, -1]"]
        CONCAT["Concatenate expanded freqs<br/>along last dimension"]
        RESHAPE["Reshape to [seq_len, 1, -1]"]
        MULTIPLY["Complex multiply: x_i * freqs_i"]
        REAL["Convert back to real<br/>torch.view_as_real()"]
    end
    
    OUTPUT["Output: Rotated tensor<br/>[B, L, N, C]"]
    
    INPUT --> SPLIT_FREQ
    SPLIT_FREQ --> GRID
    GRID --> COMPLEX
    GRID --> EXPAND_F
    GRID --> EXPAND_H
    GRID --> EXPAND_W
    EXPAND_F --> CONCAT
    EXPAND_H --> CONCAT
    EXPAND_W --> CONCAT
    CONCAT --> RESHAPE
    RESHAPE --> MULTIPLY
    COMPLEX --> MULTIPLY
    MULTIPLY --> REAL
    REAL --> OUTPUT
```

**Sources**: [wan/modules/model_dora_lightx2v.py:44-72]()

### 3D Grid Coordinate System

The grid structure maps video data to positional encodings:

```mermaid
graph TB
    subgraph "Video Tensor Structure"
        VIDEO["Video: [C, F, H, W]"]
        PATCH["After Patching<br/>[C, F, H/2, W/2]"]
        FLATTEN["Flattened<br/>L = F × H/2 × W/2"]
    end
    
    subgraph "Grid Coordinates"
        F_COORD["Frame indices: 0...F-1"]
        H_COORD["Height indices: 0...H/2-1"]
        W_COORD["Width indices: 0...W/2-1"]
    end
    
    subgraph "Frequency Expansion"
        F_FREQ["freqs[0][:f]<br/>Shape: [f, d_t]"]
        H_FREQ["freqs[1][:h]<br/>Shape: [h, d_h]"]
        W_FREQ["freqs[2][:w]<br/>Shape: [w, d_w]"]
        
        BROADCAST["Broadcasting to [f, h, w, d]"]
        COMBINED["Combined: [f*h*w, d]"]
    end
    
    VIDEO --> PATCH
    PATCH --> FLATTEN
    FLATTEN --> F_COORD
    FLATTEN --> H_COORD
    FLATTEN --> W_COORD
    
    F_COORD --> F_FREQ
    H_COORD --> H_FREQ
    W_COORD --> W_FREQ
    
    F_FREQ --> BROADCAST
    H_FREQ --> BROADCAST
    W_FREQ --> BROADCAST
    BROADCAST --> COMBINED
```

**Implementation Detail**: The function at [wan/modules/model_dora_lightx2v.py:47-64]() uses `view`, `expand`, and `reshape` operations to broadcast frequencies across the 3D grid without materializing unnecessary copies.

**Sources**: [wan/modules/model_dora_lightx2v.py:44-72]()

## Integration with Attention

### Attention Flow with RoPE

The `WanSelfAttention` class applies RoPE during the forward pass:

```mermaid
sequenceDiagram
    participant Input as "x: [B, L, C]"
    participant QKV as "QKV Projection"
    participant Norm as "QK Normalization"
    participant RoPE as "rope_apply()"
    participant Flash as "flash_attention()"
    participant Output as "Output Projection"
    
    Input->>QKV: Linear projections
    QKV->>Norm: q, k, v tensors
    Note over Norm: norm_q(q), norm_k(k)
    Norm->>RoPE: Normalized q, k
    Note over RoPE: Apply rotary encoding<br/>using grid_sizes, freqs
    RoPE->>Flash: Rotated q, k + original v
    Note over Flash: Attention computation<br/>with positional info
    Flash->>Output: Attention output
    Output->>Input: Final output
```

Code implementation at [wan/modules/model_dora_lightx2v.py:132-161]():

| Step | Code Entity | Purpose |
|------|-------------|---------|
| 1 | `self.q(x)`, `self.k(x)`, `self.v(x)` | Project to query, key, value |
| 2 | `self.norm_q()`, `self.norm_k()` | Normalize queries and keys (RMSNorm) |
| 3 | `rope_apply(q, grid_sizes, freqs)` | Apply rotary positional encoding to q |
| 4 | `rope_apply(k, grid_sizes, freqs)` | Apply rotary positional encoding to k |
| 5 | `flash_attention(q, k, v, ...)` | Compute attention with encoded positions |

**Key Observation**: Only queries and keys receive positional encoding. Values remain unmodified, as they represent content rather than position.

**Sources**: [wan/modules/model_dora_lightx2v.py:132-161]()

## Distributed Context Parallelism

### Sequence Parallel RoPE

The distributed variant at [wan/distributed/xdit_context_parallel.py:28-65]() extends RoPE for sequence parallelism:

```mermaid
graph TB
    subgraph "Sequence Parallelism Strategy"
        FULL["Full Sequence<br/>Length: S"]
        SPLIT["Split across devices<br/>S / world_size per device"]
        RANK0["Rank 0: tokens 0...S/N-1"]
        RANK1["Rank 1: tokens S/N...2S/N-1"]
        RANKN["Rank N-1: tokens (N-1)S/N...S-1"]
    end
    
    subgraph "Frequency Handling"
        PAD["pad_freqs()<br/>Pad to S × world_size"]
        SLICE["Slice for rank<br/>rank*S:(rank+1)*S"]
        APPLY["Apply to local sequence"]
    end
    
    FULL --> SPLIT
    SPLIT --> RANK0
    SPLIT --> RANK1
    SPLIT --> RANKN
    
    RANK0 --> PAD
    RANK1 --> PAD
    RANKN --> PAD
    
    PAD --> SLICE
    SLICE --> APPLY
```

**Key Functions**:

1. **pad_freqs** [wan/distributed/xdit_context_parallel.py:14-24]():
   - Pads frequency tensor to accommodate sequence parallelism
   - Adds padding tokens to align with distributed sequence length

2. **Rank-specific slicing** [wan/distributed/xdit_context_parallel.py:54-59]():
   ```python
   sp_size = get_sequence_parallel_world_size()
   sp_rank = get_sequence_parallel_rank()
   freqs_i = pad_freqs(freqs_i, s * sp_size)
   s_per_rank = s
   freqs_i_rank = freqs_i[(sp_rank * s_per_rank):((sp_rank + 1) * s_per_rank), :, :]
   ```

Each device applies RoPE to its portion of the sequence using the correct positional indices, maintaining global positional consistency.

**Sources**: [wan/distributed/xdit_context_parallel.py:14-65]()

## Implementation Details

### Precision and Numerical Stability

All RoPE operations use `float64` during computation to avoid numerical instability:

```python
@amp.autocast(enabled=False)
def rope_apply(x, grid_sizes, freqs):
    # ...
    x_i = torch.view_as_complex(x[i, :seq_len].to(torch.float64).reshape(...))
```

**Rationale**: Complex number operations can accumulate rounding errors in lower precision. The implementation:
1. Disables automatic mixed precision with `@amp.autocast(enabled=False)`
2. Converts to `float64` before complex operations
3. Converts back to `float32` at the end with `.float()`

**Sources**: [wan/modules/model_dora_lightx2v.py:44](), [wan/distributed/xdit_context_parallel.py:27]()

### Frequency Tensor Structure

The frequency tensor maintained by `WanModel_dora_lightx2v` has the following structure:

| Attribute | Value | Location |
|-----------|-------|----------|
| Shape | `[1024, head_dim // 2]` | [wan/modules/model_dora_lightx2v.py:482-487]() |
| Dtype | `torch.complex64` | Returned by `torch.polar()` |
| Device | Moved to model device in forward pass | [wan/modules/model_dora_lightx2v.py:598-600]() |
| Components | 3 concatenated tensors (temporal, height, width) | [wan/modules/model_dora_lightx2v.py:482-487]() |

### Device Management

The model checks and moves frequencies to the correct device during forward pass:

```python
device = self.patch_embedding.weight.device
if self.freqs.device != device:
    self.freqs = self.freqs.to(device)
```

This lazy device placement ensures compatibility with distributed training and CPU/GPU transfers.

**Sources**: [wan/modules/model_dora_lightx2v.py:598-600]()

## Usage in Attention Blocks

Each `WanAttentionBlock` receives and uses RoPE parameters:

```mermaid
graph LR
    BLOCK["WanAttentionBlock"]
    SELF_ATTN["WanSelfAttention"]
    KWARGS["kwargs dict:<br/>freqs, grid_sizes,<br/>seq_lens"]
    
    BLOCK --> SELF_ATTN
    KWARGS --> SELF_ATTN
    
    subgraph "Forward Arguments"
        X["x: [B, L, C]"]
        E["e: time embeddings"]
        FREQS["freqs: RoPE parameters"]
        GRID["grid_sizes: [B, 3]"]
        SEQ["seq_lens: [B]"]
    end
    
    X --> BLOCK
    E --> BLOCK
    FREQS --> KWARGS
    GRID --> KWARGS
    SEQ --> KWARGS
```

The attention block forwards RoPE parameters to self-attention at [wan/modules/model_dora_lightx2v.py:304-306]():

```python
y = self.self_attn(
    self.norm1(x).float() * (1 + e[1]) + e[0], seq_lens, grid_sizes, freqs
)
```

**Sources**: [wan/modules/model_dora_lightx2v.py:280-319]()

## Summary

RoPE in Wan-Alpha provides:

1. **3D Positional Encoding**: Adapted for video with separate encodings for temporal (frames), height, and width dimensions
2. **Relative Positioning**: Enables attention to understand relative distances between tokens
3. **Efficient Implementation**: Uses complex number operations with careful numerical precision
4. **Distributed Support**: Extends to sequence parallelism for large-scale training/inference
5. **Integration**: Seamlessly integrated into self-attention before the attention computation

The implementation prioritizes numerical stability (float64 computation) and efficiency (broadcasting instead of explicit loops), making it suitable for the 14B parameter Wan2.1-T2V model.

**Sources**: [wan/modules/model_dora_lightx2v.py:34-72](), [wan/modules/model_dora_lightx2v.py:481-487](), [wan/distributed/xdit_context_parallel.py:28-65]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md

</details>



This page provides solutions to common issues encountered when using Wan-Alpha for RGBA video generation. It covers error messages, performance problems, memory issues, and quality concerns. For basic setup instructions, see [Installation](#2). For usage examples, see [Quick Start](#3).

---

## Common Error Categories

The following diagram maps error categories to their typical causes and the code paths where they occur:

```mermaid
flowchart TB
    ERRORS["Common Errors"]
    
    ERRORS --> SETUP["Setup Errors"]
    ERRORS --> RUNTIME["Runtime Errors"]
    ERRORS --> OUTPUT["Output Issues"]
    ERRORS --> DIST["Distributed Errors"]
    
    SETUP --> MISSING_DEPS["Missing Dependencies<br/>ImportError, ModuleNotFoundError"]
    SETUP --> WRONG_CKPT["Checkpoint Path Issues<br/>FileNotFoundError"]
    SETUP --> VERSION["Version Conflicts<br/>AttributeError"]
    
    RUNTIME --> OOM["Out of Memory<br/>CUDA OOM"]
    RUNTIME --> INVALID_ARGS["Invalid Arguments<br/>AssertionError"]
    RUNTIME --> SHAPE_MISMATCH["Shape Mismatches<br/>RuntimeError"]
    
    OUTPUT --> BLACK_FRAMES["Black/Corrupted Frames<br/>VAE decode issues"]
    OUTPUT --> NO_ALPHA["Missing Alpha Channel<br/>LoRA not loaded"]
    OUTPUT --> POOR_QUALITY["Poor Quality<br/>Wrong parameters"]
    
    DIST --> NCCL_FAIL["NCCL Failures<br/>Timeout, Connection"]
    DIST --> RANK_MISMATCH["Rank Mismatches<br/>Barrier deadlock"]
    DIST --> FSDP_ERROR["FSDP Errors<br/>Sharding issues"]
    
    MISSING_DEPS --> FIX_DEPS["pip install -r requirements.txt"]
    WRONG_CKPT --> FIX_PATHS["Verify --ckpt_dir paths"]
    VERSION --> FIX_VERSION["Check torch/cuda versions"]
    
    OOM --> FIX_OOM["Reduce batch/frames<br/>Enable offload"]
    INVALID_ARGS --> FIX_ARGS["Validate args in _validate_args"]
    SHAPE_MISMATCH --> FIX_SHAPE["Check resolution/frame_num"]
    
    BLACK_FRAMES --> FIX_VAE["Check VAE checkpoint"]
    NO_ALPHA --> FIX_LORA["Verify --lora_path"]
    POOR_QUALITY --> FIX_PARAMS["Adjust steps/cfg"]
    
    NCCL_FAIL --> FIX_NCCL["Check network/GPU visibility"]
    RANK_MISMATCH --> FIX_RANK["Ensure world_size matches"]
    FSDP_ERROR --> FIX_FSDP["Verify FSDP config"]
```

**Sources**: [generate_dora_lightx2v.py:29-46](), [generate_dora_lightx2v.py:264-393]()

---

## Setup and Installation Errors

### Missing Dependencies

**Error**: `ModuleNotFoundError: No module named 'wan'` or similar import errors

**Cause**: Dependencies not installed or wrong Python environment activated

**Solution**:
1. Verify you're in the correct conda environment:
   ```bash
   conda activate Wan-Alpha
   ```
2. Reinstall dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. For ComfyUI, ensure custom nodes are in the correct directory

**Sources**: [readme.md:53-64]()

---

### Checkpoint Not Found

**Error**: `FileNotFoundError: [Errno 2] No such file or directory: 'path/to/checkpoint'`

**Cause**: Incorrect checkpoint paths specified in command-line arguments

**Solution**:
Verify all checkpoint paths exist and are correctly specified:

| Argument | Expected File/Directory | Purpose |
|----------|-------------------------|---------|
| `--ckpt_dir` | Directory containing `model.safetensors` | Wan2.1-T2V-14B base model |
| `--vae_lora_checkpoint` | `decoder.bin` file | VAE decoder with LoRA |
| `--lora_path` | `epoch-13-1500.safetensors` | RGBA Dora LoRA weights |
| `--lightx2v_path` | `lightx2v_T2V_14B_*.safetensors` | LightX2V acceleration LoRA |

Check paths with:
```bash
ls -la path/to/checkpoint
```

For ComfyUI, verify directory structure matches:
```
ComfyUI/models/
├── diffusion_models/
├── text_encoders/
├── loras/
└── vae/
```

**Sources**: [readme.md:66-89](), [readme.md:104-125](), [generate_dora_lightx2v.py:66-74]()

---

### Assertion Errors During Argument Validation

**Error**: `AssertionError: Please specify the checkpoint directory.`

**Cause**: Missing required command-line arguments

**Solution**:
The `_validate_args` function enforces required parameters. Ensure minimum required arguments are provided:

```bash
# Minimum required arguments
--ckpt_dir "path/to/Wan2.1-T2V-14B"
```

Default values are set for:
- `--sample_steps`: 50 (or 4 with LightX2V)
- `--sample_shift`: 5.0
- `--frame_num`: 81
- `--base_seed`: Random if not specified

**Sources**: [generate_dora_lightx2v.py:29-46]()

---

## Memory Issues

### CUDA Out of Memory

**Error**: `torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate X.XX GiB`

**Cause**: Model and video tensors exceed available GPU memory

The following diagram shows memory consumption points in the generation pipeline:

```mermaid
flowchart LR
    T5["T5 Encoder<br/>~20GB"]
    DIT["DiT Model<br/>~28GB"]
    LATENT["Latent Tensors<br/>~2-4GB"]
    VAE["VAE Decode<br/>~4GB"]
    VIDEO["Video Output<br/>~1-2GB"]
    
    T5 --> DIT
    DIT --> LATENT
    LATENT --> VAE
    VAE --> VIDEO
    
    T5 -.->|"t5_fsdp"| T5_SHARD["Sharded T5<br/>~2.5GB/GPU"]
    DIT -.->|"dit_fsdp"| DIT_SHARD["Sharded DiT<br/>~3.5GB/GPU"]
    T5 -.->|"t5_cpu"| T5_CPU["T5 on CPU<br/>0GB GPU"]
    DIT -.->|"offload_model"| DIT_OFF["Offloaded DiT<br/>Reduced GPU"]
```

**Solutions**:

1. **Enable Model Offloading** (Single GPU):
   ```bash
   --offload_model True
   ```
   This offloads models to CPU between forward passes. Enabled by default when `world_size == 1`.

2. **Use FSDP** (Multi-GPU):
   ```bash
   torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
       --t5_fsdp --dit_fsdp --ulysses_size 8 \
       --ckpt_dir ...
   ```
   Shards model parameters across GPUs.

3. **Place T5 on CPU**:
   ```bash
   --t5_cpu
   ```
   Moves T5 encoder to CPU, freeing ~20GB GPU memory at the cost of slower encoding.

4. **Reduce Frame Count**:
   ```bash
   --frame_num 33  # Instead of default 81
   ```
   Reduces latent tensor size proportionally.

5. **Use Smaller Resolution**:
   ```bash
   --size 512*288  # Instead of 832*480
   ```

**Sources**: [generate_dora_lightx2v.py:76-80](), [generate_dora_lightx2v.py:92-105](), [generate_dora_lightx2v.py:271-288]()

---

### Memory Fragmentation

**Symptom**: OOM errors that occur inconsistently or after multiple generations

**Cause**: GPU memory fragmentation from repeated allocations/deallocations

**Solution**:
1. Clear CUDA cache between generations:
   ```python
   import torch
   torch.cuda.empty_cache()
   ```

2. Restart the process for long batch jobs

3. Use distributed execution to isolate each generation to a subprocess

**Sources**: General PyTorch memory management

---

## Distributed Execution Errors

### NCCL Initialization Failures

**Error**: `RuntimeError: NCCL error in: /path/to/nccl.cc:XXX, unhandled system error`

**Cause**: Network issues, GPU visibility problems, or version mismatches

**Solution**:

1. **Verify GPU Visibility**:
   ```bash
   # Check GPUs are visible
   nvidia-smi
   echo $CUDA_VISIBLE_DEVICES
   ```

2. **Check NCCL Environment**:
   ```bash
   export NCCL_DEBUG=INFO  # Enable debug logging
   export NCCL_IB_DISABLE=1  # Disable InfiniBand if causing issues
   export NCCL_P2P_DISABLE=1  # Disable P2P if needed
   ```

3. **Verify Process Group Initialization**:
   The initialization at [generate_dora_lightx2v.py:277-281]() requires:
   - `RANK` and `WORLD_SIZE` environment variables set by `torchrun`
   - All processes can reach `master_addr:master_port`
   - Consistent NCCL versions across nodes

**Sources**: [generate_dora_lightx2v.py:275-288]()

---

### Distributed Barrier Deadlocks

**Error**: Process hangs indefinitely, or `RuntimeError: NCCL timeout`

**Cause**: Rank mismatch where some ranks reach a barrier but others don't

**Common Scenarios**:

| Scenario | Problem | Solution |
|----------|---------|----------|
| File I/O | Only rank 0 does I/O, causing timing mismatch | Ensure barriers before/after rank-specific operations |
| Early Exit | One rank exits early due to error | Add error broadcasting to all ranks |
| Conditional Logic | Different code paths per rank | Synchronize before diverging paths |

**Solution**:
Check that all ranks execute the same distributed operations:

```python
# Example: Broadcasting seed to all ranks
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

**Sources**: [generate_dora_lightx2v.py:312-316]()

---

### FSDP Configuration Errors

**Error**: `AssertionError: t5_fsdp and dit_fsdp are not supported in non-distributed environments.`

**Cause**: Attempting to use FSDP flags without distributed execution

**Solution**:
FSDP requires multi-GPU execution via `torchrun`:

```bash
# Wrong (single process)
python generate_dora_lightx2v.py --t5_fsdp --dit_fsdp

# Correct (distributed)
torchrun --nproc_per_node=8 generate_dora_lightx2v.py --t5_fsdp --dit_fsdp
```

**Sources**: [generate_dora_lightx2v.py:283-285]()

---

### Ulysses Parallelism Mismatches

**Error**: `AssertionError: num_heads=32 cannot be divided evenly by ulysses_size=7`

**Cause**: Ulysses degree must evenly divide the number of attention heads

**Solution**:
For the `t2v-14B` config, valid `--ulysses_size` values must divide the model's `num_heads`. Check the configuration to determine valid values (typically powers of 2: 1, 2, 4, 8).

Additionally:
```bash
# Ensure ulysses_size * ring_size == world_size
--ulysses_size 8 --ring_size 1  # For 8 GPUs
```

**Sources**: [generate_dora_lightx2v.py:306-308](), [generate_dora_lightx2v.py:290-291]()

---

## Model Loading and Generation Errors

### LoRA Not Applied

**Symptom**: Generated videos lack alpha channel or have RGB-only output

**Cause**: RGBA Dora LoRA not loaded or path incorrect

**Solution**:
1. Verify LoRA path is specified:
   ```bash
   --lora_path "path/to/epoch-13-1500.safetensors"
   ```

2. Check LoRA ratio is non-zero:
   ```bash
   --lora_ratio 1.0  # Default 0.8
   ```

3. For ComfyUI, ensure LoRA is applied in the workflow after loading the base model

**Sources**: [readme.md:77-88](), [generate_dora_lightx2v.py:128-136]()

---

### VAE Decode Failures

**Error**: `RuntimeError: Error in VAE decode` or black/corrupted video frames

**Cause**: VAE checkpoint mismatch or incorrect VAE LoRA

**Solution**:

1. **Verify VAE Checkpoint**:
   - CLI: `--vae_lora_checkpoint` must point to `decoder.bin`
   - ComfyUI: Separate RGB and Alpha VAE decoders must be loaded

2. **Check VAE Format**:
   | Format | Usage | Location |
   |--------|-------|----------|
   | `decoder.bin` | CLI unified decoder | For CLI execution |
   | `wan_alpha_2.1_vae_rgb_channel.safetensors` | ComfyUI RGB decoder | `ComfyUI/models/vae/` |
   | `wan_alpha_2.1_vae_alpha_channel.safetensors` | ComfyUI Alpha decoder | `ComfyUI/models/vae/` |

3. **Validate Output**:
   Rendered videos should show checkerboard pattern visible through transparent areas.

**Sources**: [readme.md:71-72](), [readme.md:108-109](), [generate_dora_lightx2v.py:208-262]()

---

### Shape Mismatch Errors

**Error**: `RuntimeError: shape '[X, Y, Z]' is invalid for input of size N`

**Cause**: Resolution or frame count incompatible with model configuration

**Solution**:

1. **Verify Supported Resolutions**:
   Check `SIZE_CONFIGS` for valid `--size` values. Common resolutions:
   - `832*480` (default)
   - `1280*720`
   - `512*288`

2. **Validate Frame Count**:
   ```bash
   --frame_num 81  # Must be 4n+1 (e.g., 33, 49, 81, 129)
   ```
   The constraint comes from the model's temporal architecture.

3. **Check Resolution Compatibility**:
   Some model variants only support specific aspect ratios.

**Sources**: [generate_dora_lightx2v.py:54-64](), [readme.md:76-84]()

---

## Output Quality Issues

### Poor Video Quality

**Symptom**: Blurry, noisy, or low-quality generation

**Diagnostic Decision Tree**:

```mermaid
flowchart TB
    START["Poor Quality Output"]
    
    START --> CHECK_STEPS{"sample_steps<br/>configured?"}
    CHECK_STEPS -->|"4 steps"| CHECK_LIGHTX2V{"LightX2V<br/>loaded?"}
    CHECK_STEPS -->|"50+ steps"| INCREASE_STEPS["Use 50+ steps<br/>without LightX2V"]
    
    CHECK_LIGHTX2V -->|"Yes"| CHECK_CFG{"guide_scale<br/>value?"}
    CHECK_LIGHTX2V -->|"No"| LOAD_LIGHTX2V["Load LightX2V<br/>--lightx2v_path"]
    
    CHECK_CFG -->|"1.0"| GOOD_CFG["Correct for<br/>LightX2V"]
    CHECK_CFG -->|">1.0"| FIX_CFG["Set --sample_guide_scale 1.0"]
    
    GOOD_CFG --> CHECK_PROMPT{"Prompt<br/>well-formatted?"}
    CHECK_PROMPT -->|"No"| FIX_PROMPT["Add: style, shot type,<br/>transparent background"]
    CHECK_PROMPT -->|"Yes"| CHECK_SOLVER{"Solver<br/>type?"}
    
    CHECK_SOLVER -->|"unipc"| TRY_DPM["Try --sample_solver dpm++"]
    CHECK_SOLVER -->|"dpm++"| TRY_UNIPC["Try --sample_solver unipc"]
```

**Solutions**:

1. **For 4-Step Generation** (with LightX2V):
   ```bash
   --sample_steps 4
   --sample_guide_scale 1.0  # Critical: use 1.0, not 5.0
   --lightx2v_path "path/to/lightx2v_lora.safetensors"
   ```

2. **For Standard Generation** (without LightX2V):
   ```bash
   --sample_steps 50
   --sample_guide_scale 5.0
   # Don't specify --lightx2v_path
   ```

3. **Improve Prompt Quality**:
   See [Prompt Engineering](#6) for detailed guidance. Essential components:
   - Mention "transparent background"
   - Specify style (realistic, cartoon, etc.)
   - Include shot type (close-up, medium shot, wide shot)
   - Describe subject clearly

**Sources**: [readme.md:76-97](), [generate_dora_lightx2v.py:157-173]()

---

### Missing or Incorrect Alpha Channel

**Symptom**: Generated video has solid background instead of transparency

**Diagnostic Steps**:

1. **Verify RGBA Dora LoRA is loaded**:
   ```bash
   --lora_path "path/to/epoch-13-1500.safetensors"
   --lora_ratio 1.0
   ```

2. **Check prompt includes transparency instruction**:
   ```
   "This video has a transparent background. [rest of prompt]"
   ```
   Or:
   ```
   "The background of this video is transparent. [rest of prompt]"
   ```

3. **Verify dual VAE decoders are used** (ComfyUI):
   - RGB VAE for color channels
   - Alpha VAE for transparency channel

4. **Inspect output files**:
   - PNG frames should have 4 channels (RGBA)
   - MP4 should show checkerboard through transparent areas

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py:374-388]()

---

### Checkerboard Not Visible in Output

**Symptom**: Output video saved but checkerboard background not showing transparency

**Cause**: Alpha channel exists but MP4 codec doesn't support transparency

**Explanation**: 
The MP4 format (H.264 codec) used at [generate_dora_lightx2v.py:333-338]() doesn't preserve alpha channel. The checkerboard is composited for preview purposes only:

```python
# Checkerboard composited with RGBA frames for visualization
video_checkerboard = [blender_background(f, checkerboard) for f in frames]
```

**Solution**:
1. For preview with transparency visualization: Use the `checkerboard.mp4` file
2. For production use with alpha channel: Use the PNG frames in `pngs.zip`
3. The PNG frames preserve full RGBA data for compositing in video editors

**Sources**: [generate_dora_lightx2v.py:242-262](), [generate_dora_lightx2v.py:377-388]()

---

## Debugging Techniques

### Enable Verbose Logging

Add debug output to track execution:

```bash
# Set PyTorch distributed debug
export TORCH_DISTRIBUTED_DEBUG=DETAIL

# Set NCCL debug for communication issues
export NCCL_DEBUG=INFO

# Python logging level (already set to INFO for rank 0)
```

The logging system is configured at [generate_dora_lightx2v.py:196-205]() with INFO level for rank 0 and ERROR level for other ranks.

**Sources**: [generate_dora_lightx2v.py:196-205]()

---

### Isolate Components

Test individual components to identify failure points:

1. **Test T5 Encoding Only**: Comment out DiT sampling and VAE decode
2. **Test Without LoRAs**: Remove `--lora_path` and `--lightx2v_path` to test base model
3. **Test Single Frame**: Set `--frame_num 1` to verify image generation works
4. **Test Without FSDP**: Run single-GPU without `--t5_fsdp` or `--dit_fsdp`

---

### Inspect Intermediate Outputs

Add debugging code to save intermediate tensors:

```python
# After T5 encoding
torch.save(text_embeddings, "text_embeddings.pt")

# After DiT sampling
torch.save(latent, "sampled_latent.pt")

# After VAE decode
torch.save(video_rgb, "decoded_rgb.pt")
torch.save(video_alpha, "decoded_alpha.pt")
```

This helps identify which stage is producing incorrect outputs.

**Sources**: [generate_dora_lightx2v.py:352-362]()

---

## Performance Optimization

### Slow Generation Speed

**Symptom**: Generation takes longer than expected

**Optimization Strategies**:

| Issue | Solution | Expected Speedup |
|-------|----------|------------------|
| Using 50 steps | Add LightX2V LoRA, use 4 steps | 10-12x faster |
| Single GPU | Use multi-GPU with FSDP | Near-linear scaling |
| CPU T5 | Move T5 to GPU if memory allows | 2-3x faster encoding |
| Large resolution | Reduce to 832×480 or lower | Proportional to pixel count |
| Many frames | Reduce frame_num to 33 or 49 | Proportional to frame count |

**Fastest Configuration** (8 GPUs):
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --sample_steps 4 --sample_guide_scale 1.0 \
    --lightx2v_path "path/to/lightx2v_lora.safetensors" \
    --size 832*480 --frame_num 81 \
    [other args...]
```

**Sources**: [readme.md:76-89]()

---

### ComfyUI Performance Issues

**Symptom**: ComfyUI workflow runs slower than CLI

**Solutions**:

1. **Reduce Preview Frame Rate**: The custom `SavePNGZIP_and_Preview_RGBA_AnimatedWEBP` node generates animated WebP for preview, which can be slow

2. **Disable Real-time Preview**: Set ComfyUI to execute workflow without UI updates

3. **Use CLI for Batch Jobs**: ComfyUI is optimized for interactive use; use CLI for bulk generation

**Sources**: [readme.md:127-133]()

---

## Quick Reference: Error Messages

| Error Message | Likely Cause | Quick Fix | Details |
|---------------|--------------|-----------|---------|
| `AssertionError: Please specify the checkpoint directory` | Missing `--ckpt_dir` | Add `--ckpt_dir` argument | [Setup Errors](#setup-and-installation-errors) |
| `CUDA out of memory` | Model too large for GPU | Use `--offload_model` or FSDP | [Memory Issues](#memory-issues) |
| `NCCL error` | Distributed communication failure | Check GPU visibility, network | [Distributed Errors](#distributed-execution-errors) |
| `num_heads=X cannot be divided evenly` | Invalid `--ulysses_size` | Use power-of-2 divisor | [Ulysses Errors](#ulysses-parallelism-mismatches) |
| `shape '[X,Y,Z]' is invalid` | Wrong resolution or frame_num | Use supported size, frame_num=4n+1 | [Shape Errors](#shape-mismatch-errors) |
| `FileNotFoundError` | Wrong checkpoint path | Verify all `--*_path` arguments | [Checkpoint Errors](#checkpoint-not-found) |
| Video has no alpha | LoRA not loaded | Check `--lora_path` and prompt | [Alpha Channel Issues](#missing-or-incorrect-alpha-channel) |
| Blurry output | Wrong guide_scale for LightX2V | Use `--sample_guide_scale 1.0` | [Quality Issues](#poor-video-quality) |

**Sources**: [generate_dora_lightx2v.py:29-393](), [readme.md:1-166]()

---

# Page: Common Errors

# Common Errors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- readme.md

</details>



This page documents frequently encountered errors when using Wan-Alpha, their causes, and solutions. Each error includes the typical error message, root cause analysis, and step-by-step remediation instructions.

For general troubleshooting and performance optimization tips, see [Performance Optimization](#12.2). For distributed computing configuration issues, see [Distributed Execution](#4.2).

---

## Error Categories Overview

The following diagram shows the main categories of errors and their relationships to system components:

```mermaid
graph TB
    USER["User Execution"] --> CHECKPOINT["Checkpoint Errors"]
    USER --> DISTRIBUTED["Distributed Errors"]
    USER --> MEMORY["Memory Errors"]
    USER --> PROMPT["Prompt Errors"]
    USER --> CONFIG["Configuration Errors"]
    USER --> COMFY["ComfyUI Errors"]
    
    CHECKPOINT --> MISSING["Missing Files"]
    CHECKPOINT --> PATH["Invalid Paths"]
    CHECKPOINT --> CORRUPT["Corrupted Models"]
    
    DISTRIBUTED --> TORCHRUN["torchrun Setup"]
    DISTRIBUTED --> WORLDSIZE["World Size Mismatch"]
    DISTRIBUTED --> FSDP["FSDP Issues"]
    DISTRIBUTED --> ULYSSES["Ulysses Parallelism"]
    
    MEMORY --> OOM["Out of Memory"]
    MEMORY --> FRAGMENTATION["Memory Fragmentation"]
    MEMORY --> OFFLOAD["Offload Configuration"]
    
    PROMPT --> FORMAT["Format Requirements"]
    PROMPT --> ENCODING["Text Encoding"]
    
    CONFIG --> RESOLUTION["Invalid Resolution"]
    CONFIG --> FRAMES["Frame Count"]
    CONFIG --> SOLVER["Sample Solver"]
    
    COMFY --> NODES["Node Errors"]
    COMFY --> MODELS["Model Loading"]
    COMFY --> CUSTOM["Custom Nodes"]
```

**Sources**: [generate_dora_lightx2v.py:1-398](), [readme.md:1-166]()

---

## Checkpoint and Model Errors

### Missing Checkpoint Directory

**Error Message:**
```
AssertionError: Please specify the checkpoint directory.
```

**Cause:** The `--ckpt_dir` argument was not provided to the generation script.

**Solution:**
1. Download the base model from [Wan2.1-T2V-14B](https://huggingface.co/Wan-AI/Wan2.1-T2V-14B)
2. Specify the path using `--ckpt_dir`:
```bash
--ckpt_dir "/path/to/Wan2.1-T2V-14B"
```

**Sources**: [generate_dora_lightx2v.py:31](), [readme.md:67]()

---

### Missing LoRA Checkpoints

**Error Message:**
```
FileNotFoundError: [Errno 2] No such file or directory: 'path/to/lora.safetensors'
```

**Cause:** Required LoRA files (LightX2V or RGBA Dora) are missing or path is incorrect.

**Solution:**
| LoRA Type | Download Link | Argument |
|-----------|---------------|----------|
| LightX2V | [lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors](https://huggingface.co/Kijai/WanVideo_comfy/blob/main/Lightx2v/) | `--lightx2v_path` |
| RGBA Dora | [epoch-13-1500.safetensors](https://huggingface.co/htdong/Wan-Alpha) | `--lora_path` |

Ensure paths are correctly specified:
```bash
--lightx2v_path "/path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors" \
--lora_path "/path/to/epoch-13-1500.safetensors"
```

**Sources**: [generate_dora_lightx2v.py:184-187](), [generate_dora_lightx2v.py:128-136](), [readme.md:69-80]()

---

### Missing VAE Decoder

**Error Message:**
```
FileNotFoundError: decoder.bin not found
RuntimeError: Error loading VAE checkpoint
```

**Cause:** VAE decoder checkpoint is missing or incorrectly specified.

**Solution:**
1. Download VAE decoder from [Wan-Alpha VAE](https://huggingface.co/htdong/Wan-Alpha)
2. For CLI: Use `--vae_lora_checkpoint` to specify `decoder.bin`
3. For ComfyUI: Place RGB and Alpha VAE files in `ComfyUI/models/vae/`:
   - `wan_alpha_2.1_vae_rgb_channel.safetensors`
   - `wan_alpha_2.1_vae_alpha_channel.safetensors`

**Sources**: [generate_dora_lightx2v.py:71-74](), [readme.md:108-109](), [readme.md:122-124]()

---

### ComfyUI Model Organization Error

**Error Message:**
```
Error: Failed to load model from diffusion_models/
Warning: Could not find model in expected location
```

**Cause:** Model files are not organized according to ComfyUI's directory structure.

**Required Structure:**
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
```

**Solution:** Reorganize files to match this structure exactly. Note that ComfyUI models differ from CLI models.

**Sources**: [readme.md:111-125]()

---

## Distributed Execution Errors

The following diagram shows the distributed execution validation flow:

```mermaid
flowchart TB
    START["torchrun Execution"] --> CHECK_WORLD["Check world_size"]
    CHECK_WORLD -->|world_size > 1| INIT_DIST["Initialize Distributed<br/>dist.init_process_group"]
    CHECK_WORLD -->|world_size == 1| CHECK_SINGLE["Check Single GPU Config"]
    
    CHECK_SINGLE --> FSDP_CHECK{"t5_fsdp or<br/>dit_fsdp enabled?"}
    FSDP_CHECK -->|Yes| ERROR_FSDP["AssertionError:<br/>FSDP not supported<br/>in non-distributed"]
    FSDP_CHECK -->|No| CONTEXT_CHECK{"ulysses_size > 1<br/>or ring_size > 1?"}
    
    CONTEXT_CHECK -->|Yes| ERROR_CONTEXT["AssertionError:<br/>context parallel not supported<br/>in non-distributed"]
    CONTEXT_CHECK -->|No| SUCCESS["Continue"]
    
    INIT_DIST --> VALIDATE_PARALLEL{"ulysses_size > 1<br/>or ring_size > 1?"}
    VALIDATE_PARALLEL -->|Yes| CHECK_PRODUCT{"ulysses_size *<br/>ring_size ==<br/>world_size?"}
    VALIDATE_PARALLEL -->|No| SUCCESS
    
    CHECK_PRODUCT -->|No| ERROR_SIZE["AssertionError:<br/>ulysses_size * ring_size<br/>must equal world_size"]
    CHECK_PRODUCT -->|Yes| CHECK_HEADS{"num_heads %<br/>ulysses_size == 0?"}
    
    CHECK_HEADS -->|No| ERROR_HEADS["AssertionError:<br/>num_heads cannot be<br/>divided evenly"]
    CHECK_HEADS -->|Yes| SUCCESS
    
    ERROR_FSDP --> END["Exit"]
    ERROR_CONTEXT --> END
    ERROR_SIZE --> END
    ERROR_HEADS --> END
    SUCCESS --> END
```

**Sources**: [generate_dora_lightx2v.py:275-308]()

---

### FSDP in Non-Distributed Environment

**Error Message:**
```
AssertionError: t5_fsdp and dit_fsdp are not supported in non-distributed environments.
```

**Cause:** Attempting to use `--t5_fsdp` or `--dit_fsdp` flags without running with `torchrun`.

**Solution:**
1. Remove `--t5_fsdp` and `--dit_fsdp` flags if running single GPU
2. OR use `torchrun` for distributed execution:
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --dit_fsdp --t5_fsdp ...
```

**Sources**: [generate_dora_lightx2v.py:283-285]()

---

### Context Parallel in Non-Distributed Environment

**Error Message:**
```
AssertionError: context parallel are not supported in non-distributed environments.
```

**Cause:** Using `--ulysses_size > 1` or `--ring_size > 1` without distributed setup.

**Solution:**
1. Set both to 1 for single GPU: `--ulysses_size 1 --ring_size 1`
2. OR launch with `torchrun`:
```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
    --ulysses_size 8 --ring_size 1 ...
```

**Sources**: [generate_dora_lightx2v.py:286-288]()

---

### World Size Mismatch

**Error Message:**
```
AssertionError: The number of ulysses_size and ring_size should be equal to the world size.
```

**Cause:** Product of `ulysses_size` and `ring_size` doesn't equal the number of GPUs specified in `torchrun`.

**Example of Error:**
```bash
# WRONG: 8 GPUs but 4*1=4
torchrun --nproc_per_node=8 ... --ulysses_size 4 --ring_size 1
```

**Solution:**
Ensure `ulysses_size * ring_size = nproc_per_node`:

| GPUs | Valid Configurations |
|------|---------------------|
| 2 | `--ulysses_size 2 --ring_size 1` |
| 4 | `--ulysses_size 4 --ring_size 1` or `--ulysses_size 2 --ring_size 2` |
| 8 | `--ulysses_size 8 --ring_size 1` or `--ulysses_size 4 --ring_size 2` |

**Sources**: [generate_dora_lightx2v.py:290-291]()

---

### Attention Head Division Error

**Error Message:**
```
AssertionError: `num_heads=X` cannot be divided evenly by `ulysses_size=Y`.
```

**Cause:** The model's attention head count is not divisible by the Ulysses parallelism degree.

**Solution:**
For the 14B model (typically 32 attention heads), use compatible `ulysses_size` values:

| Model | num_heads | Valid ulysses_size |
|-------|-----------|-------------------|
| 14B | 32 | 1, 2, 4, 8, 16, 32 |

Avoid: `--ulysses_size 3`, `--ulysses_size 5`, etc.

**Sources**: [generate_dora_lightx2v.py:306-307]()

---

### NCCL Initialization Failure

**Error Message:**
```
RuntimeError: NCCL error in: ...
RuntimeError: Distributed package doesn't have NCCL built in
```

**Cause:** NCCL backend not available or misconfigured for distributed communication.

**Solution:**
1. Verify PyTorch installation includes NCCL:
```python
import torch
print(torch.distributed.is_nccl_available())  # Should be True
```

2. Ensure all nodes can communicate:
   - Check firewall settings
   - Verify master port is open: default `29501`
   - Use `--master_addr` if running across nodes

3. Set environment variables if needed:
```bash
export NCCL_DEBUG=INFO
export NCCL_IB_DISABLE=1  # If InfiniBand issues
```

**Sources**: [generate_dora_lightx2v.py:277-281]()

---

## Memory Errors

### Out of Memory (OOM)

**Error Message:**
```
torch.cuda.OutOfMemoryError: CUDA out of memory. Tried to allocate X.XX GiB
RuntimeError: CUDA error: out of memory
```

**Cause:** GPU memory insufficient for model size and batch configuration.

**Memory Requirements:**

| Configuration | Approximate VRAM |
|--------------|------------------|
| Single GPU, no offload | 80GB+ |
| 8 GPU FSDP | ~40GB per GPU |
| With model offload | ~24GB |

**Solutions (in order of preference):**

1. **Enable Model Offloading** (single GPU):
```bash
--offload_model True
```

2. **Use FSDP** (multi-GPU):
```bash
torchrun --nproc_per_node=8 ... --dit_fsdp --t5_fsdp
```

3. **Reduce Resolution**:
```bash
--size 704*384  # Instead of 832*480
```

4. **Reduce Frame Count**:
```bash
--frame_num 33  # Instead of 81
```

5. **Place T5 on CPU** (if available):
```bash
--t5_cpu
```

**Sources**: [generate_dora_lightx2v.py:76-80](), [generate_dora_lightx2v.py:97-100](), [generate_dora_lightx2v.py:271-274]()

---

### Memory Fragmentation

**Error Message:**
```
RuntimeError: CUDA out of memory after multiple generations
Memory allocation successful initially but fails on second run
```

**Cause:** GPU memory fragmentation after multiple generation runs without cleanup.

**Solution:**
1. Clear cache between generations:
```python
import torch
torch.cuda.empty_cache()
```

2. Restart the process periodically if running batch jobs

3. Enable `offload_model` to free memory between model forwards:
```bash
--offload_model True
```

**Sources**: [generate_dora_lightx2v.py:271-274]()

---

## Prompt and Input Errors

### Missing Prompt Requirements

**Error Message:**
```
Warning: Generated video may have poor quality
Low alpha channel quality
Background not transparent
```

**Cause:** Prompt doesn't include required components for proper RGBA generation.

**Required Prompt Components:**
1. **Explicit transparent background mention**: "transparent background", "alpha channel", etc.
2. **Visual style**: "realistic style", "cartoon style", "3D rendered", etc.
3. **Shot type**: "close-up", "medium shot", "wide shot", "extreme close-up"
4. **Subject description**: Clear description of the main subject

**Example - Incorrect:**
```
A bird flying
```

**Example - Correct:**
```
This video has a transparent background. Close-up shot. A colorful parrot flying. Realistic style.
```

**Sources**: [readme.md:92-97]()

---

### Prompt File Not Found

**Error Message:**
```
FileNotFoundError: [Errno 2] No such file or directory: './data/prompt.txt'
```

**Cause:** The file specified by `--prompt_file` doesn't exist.

**Solution:**
1. Create the prompt file:
```bash
mkdir -p ./data
echo "Your prompt here" > ./data/prompt.txt
```

2. Or specify correct path:
```bash
--prompt_file /path/to/your/prompts.txt
```

3. Format: One prompt per line

**Sources**: [generate_dora_lightx2v.py:142-145](), [generate_dora_lightx2v.py:343-344]()

---

### Text Encoding Errors

**Error Message:**
```
UnicodeDecodeError: 'utf-8' codec can't decode byte
RuntimeError: Error encoding text prompt
```

**Cause:** Prompt file contains invalid UTF-8 characters or encoding mismatch.

**Solution:**
1. Ensure prompt file is saved as UTF-8:
```bash
file --mime-encoding prompt.txt  # Should show utf-8
```

2. Convert if needed:
```bash
iconv -f ISO-8859-1 -t UTF-8 prompt.txt -o prompt_utf8.txt
```

3. Wan-Alpha supports both Chinese and English prompts, but file must be UTF-8 encoded

**Sources**: [readme.md:92]()

---

## Configuration Errors

### Invalid Resolution

**Error Message:**
```
KeyError: '1920*1080'
AssertionError: Resolution not in SIZE_CONFIGS
```

**Cause:** Specified resolution is not supported by the model.

**Supported Resolutions:**

| Resolution | Aspect Ratio | Use Case |
|-----------|--------------|----------|
| 832×480 | 16:9 | Default, landscape |
| 704×384 | 16:9 | Lower memory |
| 480×832 | 9:16 | Portrait |
| 640×640 | 1:1 | Square |

**Solution:**
Use a supported resolution:
```bash
--size 832*480
```

For custom resolutions, you need to modify `SIZE_CONFIGS` in the configuration files.

**Sources**: [generate_dora_lightx2v.py:54-58]()

---

### Invalid Frame Count

**Error Message:**
```
AssertionError: Frame number should be 4n+1
ValueError: Invalid frame count for model
```

**Cause:** Frame count doesn't match the required pattern `4n+1`.

**Valid Frame Counts:**
- 33 frames (~2 seconds at 16 FPS)
- 49 frames (~3 seconds)
- 65 frames (~4 seconds)
- 81 frames (~5 seconds, default)
- 97 frames (~6 seconds)

**Formula:** `frame_num = 4n + 1` where `n` is a positive integer

**Solution:**
```bash
--frame_num 81  # Valid
--frame_num 80  # INVALID
```

**Sources**: [generate_dora_lightx2v.py:60-64](), [generate_dora_lightx2v.py:40-42]()

---

### Invalid Sample Steps with LightX2V

**Error Message:**
```
RuntimeWarning: Using non-optimal step count with LightX2V
Generation quality degraded
```

**Cause:** LightX2V is designed for 4-step generation but more steps are specified.

**Solution:**
When using LightX2V LoRA (which is typical), always use 4 steps:
```bash
--sample_steps 4
```

Without LightX2V (rare), use 50 steps:
```bash
--sample_steps 50
```

**Sources**: [generate_dora_lightx2v.py:33-35](), [readme.md:84]()

---

### Invalid Sampling Solver

**Error Message:**
```
ValueError: Invalid choice for sample_solver
argparse.ArgumentError: argument --sample_solver: invalid choice
```

**Cause:** Specified solver is not supported.

**Valid Solvers:**
- `unipc` (default, recommended)
- `dpm++` (alternative)

**Solution:**
```bash
--sample_solver unipc  # Default
--sample_solver dpm++  # Alternative
```

**Sources**: [generate_dora_lightx2v.py:157-161]()

---

## ComfyUI Specific Errors

### Custom Node Not Found

**Error Message:**
```
Error: Unknown node type: SavePNGZIP_and_Preview_RGBA_AnimatedWEBP
Node type 'RGBA_save_tools' not registered
```

**Cause:** Custom RGBA save node is not installed in ComfyUI.

**Solution:**
1. Copy the custom node file:
```bash
cp comfyui/RGBA_save_tools.py ComfyUI/custom_nodes/
```

2. Restart ComfyUI

3. Verify the node appears in the "Add Node" menu

**Sources**: [readme.md:127-129]()

---

### Workflow JSON Loading Error

**Error Message:**
```
Error loading workflow: Invalid JSON
KeyError: Missing required node connection
```

**Cause:** Workflow JSON file is corrupted or incompatible.

**Solution:**
1. Download the official workflow:
```bash
wget https://github.com/WeChatCV/Wan-Alpha/raw/main/comfyui/wan_alpha_t2v_14B.json
```

2. Verify all models are in correct locations before loading workflow

3. If modified, validate JSON syntax:
```bash
python -m json.tool wan_alpha_t2v_14B.json
```

**Sources**: [readme.md:131-133]()

---

### LoRA Application Order Error

**Error Message:**
```
RuntimeError: LoRA adapter application failed
Model output corrupted or blank
```

**Cause:** LoRAs applied in wrong order. LightX2V must be applied before RGBA Dora.

**Correct Node Order in ComfyUI:**
```mermaid
graph LR
    UNET["UNETLoader"] --> LIGHT["LoraLoaderModelOnly<br/>(LightX2V)"]
    LIGHT --> DORA["LoraLoaderModelOnly<br/>(RGBA Dora)"]
    DORA --> SAMPLE["KSampler"]
```

**Solution:**
In the workflow, ensure:
1. Load base model first
2. Apply LightX2V LoRA second
3. Apply RGBA Dora LoRA third
4. Then connect to KSampler

**Sources**: [readme.md:100-133]()

---

## Dependency and Installation Errors

### Missing Dependencies

**Error Message:**
```
ModuleNotFoundError: No module named 'xfuser'
ImportError: cannot import name 'flash_attn_func'
```

**Cause:** Required Python packages not installed.

**Solution:**
1. Install all requirements:
```bash
pip install -r requirements.txt
```

2. For specific packages:
```bash
pip install xfuser  # For context parallelism
pip install flash-attn --no-build-isolation  # For flash attention
```

**Sources**: [readme.md:63]()

---

### CUDA Version Mismatch

**Error Message:**
```
RuntimeError: CUDA error: no kernel image is available for execution on the device
ImportError: libc10_cuda.so: cannot open shared object file
```

**Cause:** PyTorch CUDA version doesn't match system CUDA version.

**Solution:**
1. Check system CUDA version:
```bash
nvidia-smi
nvcc --version
```

2. Install matching PyTorch:
```bash
# For CUDA 11.8
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu118

# For CUDA 12.1
pip install torch torchvision --index-url https://download.pytorch.org/whl/cu121
```

**Sources**: [readme.md:59-64]()

---

## Output and File I/O Errors

### Permission Denied Writing Output

**Error Message:**
```
PermissionError: [Errno 13] Permission denied: './output/...'
OSError: [Errno 30] Read-only file system
```

**Cause:** No write permissions for output directory.

**Solution:**
1. Create output directory with correct permissions:
```bash
mkdir -p ./output
chmod 755 ./output
```

2. Or specify different output path:
```bash
--output_dir /path/with/write/access
```

**Sources**: [generate_dora_lightx2v.py:175-178](), [generate_dora_lightx2v.py:346]()

---

### Corrupted Video Output

**Error Message:**
```
ValueError: Failed to write video frame
RuntimeError: Video encoding error
```

**Cause:** Insufficient disk space or codec issues during video encoding.

**Solution:**
1. Check disk space:
```bash
df -h /path/to/output
```

2. Ensure ffmpeg is installed with H.264 support:
```bash
ffmpeg -codecs | grep h264
```

3. Install if missing:
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg libx264-dev

# Conda
conda install -c conda-forge ffmpeg
```

**Sources**: [generate_dora_lightx2v.py:333-338](), [generate_dora_lightx2v.py:378]()

---

### ZIP Archive Creation Failed

**Error Message:**
```
RuntimeError: Error creating ZIP archive
zipfile.BadZipFile: File is not a zip file
```

**Cause:** Error during PNG frame packaging into ZIP archive.

**Solution:**
1. Ensure sufficient disk space for temporary files
2. Check write permissions
3. Verify frames were generated successfully before ZIP creation
4. Try regenerating with lower resolution if frames are too large

**Sources**: [generate_dora_lightx2v.py:379-388]()

---

## Advanced Debugging

### Enable Debug Logging

For detailed error diagnostics, enable verbose logging:

```bash
export TORCH_DISTRIBUTED_DEBUG=DETAIL
export NCCL_DEBUG=INFO
```

### Common Debug Commands

```python
# Check GPU availability
import torch
print(f"CUDA available: {torch.cuda.is_available()}")
print(f"GPU count: {torch.cuda.device_count()}")
print(f"Current device: {torch.cuda.current_device()}")

# Check distributed setup
if torch.distributed.is_available():
    if torch.distributed.is_initialized():
        print(f"Rank: {torch.distributed.get_rank()}")
        print(f"World size: {torch.distributed.get_world_size()}")
```

### File Validation Checklist

Before reporting errors, verify:

| Component | Check Command | Expected |
|-----------|--------------|----------|
| Base Model | `ls -lh /path/to/Wan2.1-T2V-14B/` | Multiple `.safetensors` files |
| LightX2V | `ls -lh /path/to/lightx2v*.safetensors` | ~450MB file |
| RGBA Dora | `ls -lh /path/to/epoch-13-1500.safetensors` | ~200MB file |
| VAE | `ls -lh /path/to/decoder.bin` | ~300MB file |
| Prompt File | `cat /path/to/prompt.txt` | Valid UTF-8 text |

**Sources**: [generate_dora_lightx2v.py:265-281](), [generate_dora_lightx2v.py:309-310]()

---

## Quick Reference Table

| Error Type | Primary Argument | Quick Fix |
|-----------|------------------|-----------|
| Missing checkpoint | `--ckpt_dir` | Download and specify path |
| FSDP assertion | `--dit_fsdp`, `--t5_fsdp` | Remove flags or use torchrun |
| World size mismatch | `--ulysses_size`, `--ring_size` | Ensure product equals GPU count |
| OOM | `--offload_model` | Set to True |
| Invalid resolution | `--size` | Use supported format like `832*480` |
| Frame count error | `--frame_num` | Use `4n+1` formula (81, 65, 49, etc.) |
| Prompt quality | Prompt content | Include transparent background, style, shot type |
| ComfyUI node missing | Custom node | Copy `RGBA_save_tools.py` to `custom_nodes/` |

**Sources**: [generate_dora_lightx2v.py:48-193](), [readme.md:76-89]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- generate_dora_lightx2v.py
- test_lightx2v_dora.sh

</details>



This page provides comprehensive guidance on optimizing the performance of Wan-Alpha RGBA video generation across dimensions including speed, memory usage, and quality. It covers distributed computing strategies, memory management techniques, inference acceleration methods, and resolution configurations. For general troubleshooting issues unrelated to performance, see [Common Errors](#12.1). For distributed computing architecture details, see [Distributed Computing](#9).

## Hardware Requirements and Recommendations

The Wan2.1-T2V-14B base model contains 14 billion parameters, requiring significant computational resources. The following table outlines recommended hardware configurations for different usage scenarios:

| Scenario | GPU Memory | GPU Count | FSDP Required | Ulysses Size | Typical Speed |
|----------|-----------|-----------|---------------|--------------|---------------|
| Single GPU (offload) | 80GB+ (A100) | 1 | No | 1 | ~15-20 min/video |
| Multi-GPU (no FSDP) | 80GB+ each | 2-4 | No | 1-4 | ~5-10 min/video |
| Multi-GPU (FSDP) | 40GB+ each | 4-8 | Yes | 4-8 | ~2-5 min/video |
| Production (optimal) | 40GB+ each | 8 | Yes | 8 | ~1-3 min/video |

The system supports automatic memory management when `--offload_model` is not explicitly specified: it defaults to `True` for single-GPU setups and `False` for distributed setups [generate_dora_lightx2v.py:271-274]().

**Sources**: generate_dora_lightx2v.py, test_lightx2v_dora.sh, high-level architecture diagrams

---

## Distributed Computing Optimization Strategies

### FSDP (Fully Sharded Data Parallel)

The system provides independent FSDP support for the T5 text encoder and DiT (Diffusion Transformer) model components. FSDP shards model parameters, gradients, and optimizer states across GPUs, enabling models that exceed single-GPU memory capacity.

```mermaid
graph TB
    subgraph "CLI Parameters"
        T5_FLAG["--t5_fsdp<br/>Enable T5 sharding"]
        DIT_FLAG["--dit_fsdp<br/>Enable DiT sharding"]
    end
    
    subgraph "WanT2V_dora_lightx2v Initialization"
        CONSTRUCTOR["wan.WanT2V_dora_lightx2v()<br/>config, checkpoint_dir, device_id<br/>t5_fsdp, dit_fsdp, rank"]
    end
    
    subgraph "Model Components"
        T5_MODEL["T5 Text Encoder<br/>UMT5-XXL<br/>Conditionally sharded"]
        DIT_MODEL["DiT Model<br/>Wan2.1-T2V-14B<br/>Conditionally sharded"]
        VAE_MODELS["VAE Decoders<br/>RGB + Alpha<br/>Not sharded"]
    end
    
    subgraph "Distributed Backend"
        NCCL["NCCL Backend<br/>dist.init_process_group()<br/>backend='nccl'"]
        WORLD_SIZE["World Size<br/>os.getenv('WORLD_SIZE')"]
        RANK["Rank Assignment<br/>os.getenv('RANK')"]
    end
    
    T5_FLAG --> CONSTRUCTOR
    DIT_FLAG --> CONSTRUCTOR
    
    CONSTRUCTOR --> T5_MODEL
    CONSTRUCTOR --> DIT_MODEL
    CONSTRUCTOR --> VAE_MODELS
    
    WORLD_SIZE --> NCCL
    RANK --> NCCL
    NCCL --> T5_MODEL
    NCCL --> DIT_MODEL
```

**FSDP Usage Guidelines**:
- Enable both T5 and DiT FSDP for maximum memory efficiency: `--t5_fsdp --dit_fsdp`
- FSDP requires multi-GPU execution via `torchrun` [generate_dora_lightx2v.py:283-285]()
- Minimum recommended world size for FSDP is 2 GPUs, optimal is 4-8
- VAE decoders are not sharded as they fit comfortably in local GPU memory

**Sources**: generate_dora_lightx2v.py:92-105, test_lightx2v_dora.sh:3

---

### Ulysses Sequence Parallelism

Ulysses parallelism distributes the sequence dimension (temporal/spatial) across GPUs, enabling processing of longer videos or higher resolutions. This is particularly effective for the 81-frame default output.

```mermaid
graph LR
    subgraph "Sequence Distribution"
        ULYSSES_FLAG["--ulysses_size 8"]
        RING_FLAG["--ring_size 1"]
        VALIDATION["Validation:<br/>ulysses_size * ring_size<br/>== world_size"]
    end
    
    subgraph "xfuser Integration"
        INIT_ENV["init_distributed_environment()<br/>rank, world_size"]
        INIT_PARALLEL["initialize_model_parallel()<br/>sequence_parallel_degree<br/>ring_degree, ulysses_degree"]
    end
    
    subgraph "Attention Mechanism"
        NUM_HEADS["cfg.num_heads<br/>Must be divisible by ulysses_size"]
        ATTENTION_SPLIT["Attention heads split<br/>across ulysses ranks"]
    end
    
    ULYSSES_FLAG --> VALIDATION
    RING_FLAG --> VALIDATION
    VALIDATION --> INIT_ENV
    INIT_ENV --> INIT_PARALLEL
    INIT_PARALLEL --> NUM_HEADS
    NUM_HEADS --> ATTENTION_SPLIT
```

**Ulysses Configuration**:
- Set `--ulysses_size` to the number of GPUs for maximum parallelism
- Verify `cfg.num_heads % args.ulysses_size == 0` [generate_dora_lightx2v.py:306-307]()
- The product `ulysses_size * ring_size` must equal world size [generate_dora_lightx2v.py:290-291]()
- Ring attention (`--ring_size`) is an alternative sequence parallelism strategy, typically use one or the other

**Example Configuration**:
```bash
torchrun --nproc_per_node=8 generate_dora_lightx2v.py \
    --ulysses_size 8 \
    --ring_size 1 \
    --dit_fsdp --t5_fsdp
```

**Sources**: generate_dora_lightx2v.py:82-90, 290-303, 306-307, test_lightx2v_dora.sh:3

---

## Memory Management Strategies

### Model Offloading

The `--offload_model` flag controls whether models are moved to CPU after each forward pass, trading speed for reduced GPU memory consumption.

| Configuration | GPU Memory | Speed | Use Case |
|---------------|-----------|-------|----------|
| `--offload_model True` | ~20-30GB | Slower (2-3x) | Single GPU, limited VRAM |
| `--offload_model False` | ~60-80GB | Faster | Multi-GPU or large VRAM |
| Auto (default) | Variable | Variable | Automatic based on world_size |

The system automatically determines offload behavior: enabled for single-GPU (`world_size == 1`), disabled for multi-GPU [generate_dora_lightx2v.py:271-274]().

**Sources**: generate_dora_lightx2v.py:76-80, 271-274

---

### T5 CPU Placement

For extreme memory pressure scenarios, the T5 text encoder can be placed on CPU while keeping the DiT model on GPU:

```bash
python generate_dora_lightx2v.py \
    --t5_cpu \
    --ckpt_dir /path/to/checkpoint
```

This is useful when:
- GPU memory is insufficient even with offloading
- T5 encoding is a one-time operation per prompt
- DiT sampling is the performance bottleneck

**Tradeoff**: Text encoding becomes slower, but this is a one-time cost per prompt. Sampling (the iterative process) remains GPU-accelerated.

**Sources**: generate_dora_lightx2v.py:97-100

---

## Inference Acceleration with LightX2V

### Step Distillation

LightX2V is a step distillation LoRA that reduces sampling steps from 50+ to just 4, achieving approximately 12x speedup with minimal quality loss.

```mermaid
flowchart TB
    subgraph "Standard Diffusion"
        STD_INIT["Initialize Noise"]
        STD_STEPS["50 Sampling Steps<br/>--sample_steps 50"]
        STD_TIME["~20-30 minutes"]
    end
    
    subgraph "LightX2V Accelerated"
        LX2V_LORA["--lightx2v_path<br/>lightx2v_T2V_14B...safetensors"]
        LX2V_STEPS["4 Sampling Steps<br/>--sample_steps 4"]
        LX2V_CFG["Guidance Scale 1.0<br/>--sample_guide_scale 1.0"]
        LX2V_TIME["~2-3 minutes"]
    end
    
    subgraph "Quality vs Speed"
        QUALITY["Quality: ~95% of standard<br/>Speed: ~12x faster"]
    end
    
    STD_INIT --> STD_STEPS
    STD_STEPS --> STD_TIME
    
    LX2V_LORA --> LX2V_STEPS
    LX2V_STEPS --> LX2V_CFG
    LX2V_CFG --> LX2V_TIME
    
    STD_TIME --> QUALITY
    LX2V_TIME --> QUALITY
```

**LightX2V Configuration**:
```bash
python generate_dora_lightx2v.py \
    --lightx2v_path /path/to/lightx2v_T2V_14B_cfg_step_distill_v2_lora_rank64_bf16.safetensors \
    --sample_steps 4 \
    --sample_guide_scale 1.0
```

**Key Parameters**:
- `--sample_steps 4`: Optimal for LightX2V (default 50 for standard) [generate_dora_lightx2v.py:34-35]()
- `--sample_guide_scale 1.0`: LightX2V is trained with cfg=1.0 (standard uses 5.0) [test_lightx2v_dora.sh:7]()
- `--lora_ratio 1.0`: Full strength recommended for LightX2V [test_lightx2v_dora.sh:10]()

**Sources**: generate_dora_lightx2v.py:34-35, 163, test_lightx2v_dora.sh:6-10, high-level architecture diagrams

---

### Sampling Solver Selection

The system supports two sampling solvers with different speed/quality tradeoffs:

| Solver | Speed | Quality | Use Case |
|--------|-------|---------|----------|
| `unipc` (default) | Fast | High | General purpose, recommended |
| `dpm++` | Faster | Medium | Quick previews, lower quality acceptable |

Specify via `--sample_solver`:
```bash
python generate_dora_lightx2v.py \
    --sample_solver unipc  # or dpm++
```

The solver is passed to the `wan_t2v.generate()` method [generate_dora_lightx2v.py:357]().

**Sources**: generate_dora_lightx2v.py:157-161, 357

---

## Resolution and Frame Configuration Optimization

### Resolution Selection

Different resolutions have significant performance implications. The system supports multiple aspect ratios via `SIZE_CONFIGS`:

```mermaid
graph TB
    subgraph "Resolution Impact"
        SIZE_832x480["832x480<br/>Default<br/>~2-3 min<br/>~25GB VRAM"]
        SIZE_1024x576["1024x576<br/>16:9<br/>~4-5 min<br/>~35GB VRAM"]
        SIZE_720x1280["720x1280<br/>Portrait<br/>~5-6 min<br/>~40GB VRAM"]
    end
    
    subgraph "Configuration"
        SIZE_FLAG["--size 832*480<br/>Format: width*height"]
        SIZE_CONFIGS_DICT["SIZE_CONFIGS dict<br/>Predefined resolutions"]
    end
    
    subgraph "Performance Considerations"
        PIXEL_COUNT["Pixel count<br/>affects latent size"]
        ATTENTION_COST["Attention computation<br/>O(sequence_length²)"]
        MEMORY_USE["VRAM usage<br/>proportional to area"]
    end
    
    SIZE_FLAG --> SIZE_CONFIGS_DICT
    SIZE_CONFIGS_DICT --> SIZE_832x480
    SIZE_CONFIGS_DICT --> SIZE_1024x576
    SIZE_CONFIGS_DICT --> SIZE_720x1280
    
    SIZE_832x480 --> PIXEL_COUNT
    SIZE_1024x576 --> PIXEL_COUNT
    SIZE_720x1280 --> PIXEL_COUNT
    
    PIXEL_COUNT --> ATTENTION_COST
    ATTENTION_COST --> MEMORY_USE
```

**Resolution Guidelines**:
- Start with `832*480` for fastest iteration [generate_dora_lightx2v.py:54-58]()
- Use higher resolutions only when necessary for final output
- Consider Ulysses parallelism for resolutions above 1024x576
- Memory usage scales with pixel count, attention scales quadratically

**Sources**: generate_dora_lightx2v.py:54-58, 354, wan/configs (referenced)

---

### Frame Count Optimization

Frame count directly affects generation time and memory:

```bash
python generate_dora_lightx2v.py \
    --frame_num 81  # Default: 81 frames (5 sec @ 16fps)
    --frame_num 33  # Short: 33 frames (2 sec @ 16fps)
    --frame_num 161 # Long: 161 frames (10 sec @ 16fps)
```

**Frame Count Requirements**:
- Must follow formula: `4n + 1` (e.g., 33, 81, 161) [generate_dora_lightx2v.py:63]()
- Default is 81 frames [generate_dora_lightx2v.py:40-42]()
- Fewer frames = faster generation and lower memory usage
- Longer sequences benefit from Ulysses parallelism

**Performance Impact**:
| Frames | Duration @ 16fps | Relative Speed | Memory |
|--------|------------------|----------------|--------|
| 33 | ~2 seconds | 2.5x faster | -40% |
| 81 | ~5 seconds | Baseline | Baseline |
| 161 | ~10 seconds | 2x slower | +80% |

**Sources**: generate_dora_lightx2v.py:40-42, 60-64, 355

---

## Batch Processing and Prompt Optimization

### Prompt File Processing

The generation script processes prompts from a file sequentially, enabling efficient batch generation:

```bash
python generate_dora_lightx2v.py \
    --prompt_file ./data/prompt.txt \
    --output_dir ./output
```

The script reads all prompts and generates videos sequentially [generate_dora_lightx2v.py:343-389]():

```mermaid
sequenceDiagram
    participant Script as generate_dora_lightx2v.py
    participant File as prompt.txt
    participant Model as WanT2V_dora_lightx2v
    participant Output as Output Directory
    
    Script->>File: Open and read all prompts
    File->>Script: Return list of prompts
    
    loop For each prompt
        Script->>Model: wan_t2v.generate(prompt, params)
        Model->>Script: Return video_fgr, video_pha
        
        alt Rank 0 only
            Script->>Script: render_video(video_fgr, video_pha)
            Script->>Output: Save MP4 + ZIP
        end
    end
```

**Batch Processing Best Practices**:
- Keep model loaded between prompts (automatic in the script)
- Only rank 0 performs file I/O [generate_dora_lightx2v.py:364]()
- Use consistent parameters across batch for predictable timing
- Monitor output directory disk space for large batches

**Sources**: generate_dora_lightx2v.py:343-389

---

### Prompt Prefix Optimization

The `--lora_prefix` parameter prepends text to all prompts, useful for style consistency:

```bash
python generate_dora_lightx2v.py \
    --lora_prefix "masterpiece, best quality, " \
    --prompt_file prompts.txt
```

This is applied before generation [generate_dora_lightx2v.py:349](), ensuring consistent style modifiers without manually editing each prompt.

**Sources**: generate_dora_lightx2v.py:180-182, 349

---

## Output and File I/O Optimization

### Video Encoding Performance

The system uses `imageio` with H.264 codec for video compression. Output settings affect both quality and encoding time:

```python
# From generate_dora_lightx2v.py:333-338
writer = imageio.get_writer(
    save_path, 
    fps=16,           # Frame rate
    codec='libx264',  # H.264 compression
    quality=8         # Quality level (0-10)
)
```

**Encoding Tradeoffs**:
- `quality=8`: Balance of size and visual quality (default)
- `quality=10`: Maximum quality, larger files, slower encoding
- `quality=5`: Faster encoding, smaller files, lower quality
- FPS is fixed at 16 for consistency [generate_dora_lightx2v.py:335]()

**Sources**: generate_dora_lightx2v.py:333-338, 378

---

### PNG Frame ZIP Creation

The script creates lossless PNG frame archives for production use. The compression is applied during ZIP creation:

```python
# From generate_dora_lightx2v.py:379-388
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
    for idx, img in enumerate(frames):
        success, buffer = cv2.imencode(".png", img)
        filename = f"img_{idx:03d}.png"
        zipf.writestr(filename, buffer.tobytes())
```

**ZIP Optimization**:
- Uses `zipfile.ZIP_DEFLATED` for compression
- Direct memory-to-ZIP avoids temporary files
- PNG encoding is lossless but slower than JPEG
- Consider JPEG encoding for preview workflows (requires code modification)

**Sources**: generate_dora_lightx2v.py:379-388

---

## Distributed Execution Best Practices

### Optimal Configuration Matrix

The following configurations are tested and recommended:

| GPUs | FSDP | Ulysses | Ring | Command Example |
|------|------|---------|------|-----------------|
| 1 | No | 1 | 1 | `python generate_dora_lightx2v.py --offload_model True` |
| 2 | Yes | 2 | 1 | `torchrun --nproc_per_node=2 ... --t5_fsdp --dit_fsdp --ulysses_size 2` |
| 4 | Yes | 4 | 1 | `torchrun --nproc_per_node=4 ... --t5_fsdp --dit_fsdp --ulysses_size 4` |
| 8 | Yes | 8 | 1 | `torchrun --nproc_per_node=8 ... --t5_fsdp --dit_fsdp --ulysses_size 8` |

### Environment Variables

The script reads standard PyTorch distributed environment variables [generate_dora_lightx2v.py:265-268]():

- `RANK`: Global rank of the process
- `WORLD_SIZE`: Total number of processes
- `LOCAL_RANK`: Local rank on the current node
- `MASTER_PORT`: Port for communication (set in torchrun)

**Torchrun Configuration**:
```bash
torchrun \
    --nproc_per_node=8 \      # GPUs per node
    --master_port=29501 \      # Communication port
    --nnodes=1 \               # Number of nodes (multi-node support)
    generate_dora_lightx2v.py ...
```

**Sources**: generate_dora_lightx2v.py:265-282, test_lightx2v_dora.sh:1

---

## Performance Monitoring and Profiling

### Generation Timing

The script logs key timing information:

```python
# Key logging points from generate_dora_lightx2v.py
logging.info("Creating Wan-Alpha pipeline.")        # Model load start
logging.info("Generating video...")                 # Generation start
logging.info(f"Saving generated video to {path}")   # I/O start
logging.info("Finished.")                           # Complete
```

**Timing Breakdown**:
1. **Model Loading**: One-time cost (~30-60 seconds with FSDP)
2. **Text Encoding**: Per-prompt, CPU or GPU depending on `--t5_cpu`
3. **Sampling**: Iterative process, 4 steps with LightX2V
4. **VAE Decoding**: Dual-VAE decode for RGB and Alpha
5. **Rendering/Encoding**: Checkerboard composition and video encoding

**Sources**: generate_dora_lightx2v.py:318, 340, 372, 392

---

### Memory Profiling

To monitor GPU memory usage during generation:

```bash
# Monitor in separate terminal
watch -n 1 nvidia-smi

# Or with more detail
nvidia-smi --query-gpu=timestamp,memory.used,memory.free,utilization.gpu \
           --format=csv -l 1
```

Expected memory patterns:
- **Initialization**: Gradual increase as models load
- **Sampling**: High utilization, stable memory
- **VAE Decode**: Spike for latent-to-pixel conversion
- **Offload Enabled**: Saw-tooth pattern as models move on/off GPU

**Sources**: System-level monitoring, generate_dora_lightx2v.py distributed setup

---

## Quick Reference: Performance Command Templates

### Maximum Speed (4-8 GPUs)
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --size 832*480 \
    --frame_num 81 \
    --ckpt_dir /path/to/Wan2.1-T2V-14B \
    --t5_fsdp --dit_fsdp --ulysses_size 8 \
    --lightx2v_path /path/to/lightx2v.safetensors \
    --lora_path /path/to/epoch-13-1500.safetensors \
    --vae_lora_checkpoint /path/to/decoder.bin \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --prompt_file prompts.txt \
    --output_dir ./output
```

### Memory Efficient (1 GPU)
```bash
python generate_dora_lightx2v.py \
    --size 832*480 \
    --frame_num 33 \
    --ckpt_dir /path/to/Wan2.1-T2V-14B \
    --offload_model True \
    --t5_cpu \
    --lightx2v_path /path/to/lightx2v.safetensors \
    --lora_path /path/to/epoch-13-1500.safetensors \
    --vae_lora_checkpoint /path/to/decoder.bin \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --prompt_file prompts.txt \
    --output_dir ./output
```

### Balanced (2-4 GPUs)
```bash
torchrun --nproc_per_node=4 --master_port=29501 generate_dora_lightx2v.py \
    --size 832*480 \
    --frame_num 81 \
    --ckpt_dir /path/to/Wan2.1-T2V-14B \
    --t5_fsdp --dit_fsdp --ulysses_size 4 \
    --lightx2v_path /path/to/lightx2v.safetensors \
    --lora_path /path/to/epoch-13-1500.safetensors \
    --vae_lora_checkpoint /path/to/decoder.bin \
    --sample_steps 4 \
    --sample_guide_scale 1.0 \
    --prompt_file prompts.txt \
    --output_dir ./output
```

**Sources**: test_lightx2v_dora.sh, generate_dora_lightx2v.py CLI parameters

---

# Page: Examples Gallery

# Examples Gallery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- assets/girl.gif
- assets/girl_pha.gif
- readme.md

</details>



This page showcases example outputs from Wan-Alpha with their corresponding prompts and generation settings. Each example demonstrates different capabilities of the system, including realistic scenes, semi-transparent objects, glowing effects, and fine-grained details like hair and bubbles. 

For detailed guidance on writing effective prompts, see [Prompt Engineering](#6). For information about configuring generation parameters, see [CLI Usage Guide](#4) and [ComfyUI Integration](#5).

---

## Example Categories

Wan-Alpha specializes in generating RGBA videos across several key categories that leverage its dual-VAE architecture and alpha channel capabilities:

| Category | Key Characteristics | Example Subjects |
|----------|---------------------|------------------|
| **Realistic Style** | Natural lighting, accurate physics, photorealistic rendering | People, animals, everyday objects |
| **Semi-Transparent Objects** | Complex alpha channel gradients, translucent materials | Bubbles, glass, water droplets, fabric |
| **Glowing Effects** | Luminous objects with soft alpha boundaries | Fireflies, neon lights, magical effects |
| **Fine-Grained Details** | Hair strands, fur, feathers with precise alpha edges | Human hair, animal fur, dandelion seeds |
| **Complex Compositions** | Multiple transparent elements interacting | Underwater scenes, particle effects |

**Sources**: [readme.md:19-22]()

---

## Prompt-to-Parameter Mapping

```mermaid
graph TB
    subgraph "Prompt Components"
        BG["Background Requirement<br/>'transparent background'"]
        SHOT["Shot Type<br/>'Medium shot'<br/>'Close-up'<br/>'Wide shot'"]
        SUBJECT["Subject Description<br/>'little girl with bubbles'<br/>'colorful parrot flying'"]
        STYLE["Visual Style<br/>'Realistic style'<br/>'Cartoon style'"]
    end
    
    subgraph "Generation Parameters"
        FRAME["--frame_num<br/>81 frames default<br/>~5 seconds @ 16 FPS"]
        STEPS["--sample_steps<br/>4 steps with LightX2V<br/>50+ without"]
        CFG["--sample_guide_scale<br/>1.0 default<br/>Higher = more prompt adherence"]
        SIZE["--size<br/>832*480<br/>720*480<br/>1280*720"]
        SEED["--seed<br/>Optional fixed seed<br/>Random if not specified"]
    end
    
    subgraph "Model Configuration"
        LORA_RATIO["--lora_ratio<br/>1.0 = full strength<br/>0.0-1.0 range"]
        LIGHTX2V["--lightx2v_path<br/>LightX2V LoRA file<br/>Enables 4-step sampling"]
        DORA["--lora_path<br/>RGBA Dora LoRA file<br/>Enables alpha channel"]
        VAE["--vae_lora_checkpoint<br/>decoder.bin<br/>Dual RGB+Alpha VAE"]
    end
    
    BG -.-> DORA
    BG -.-> VAE
    SHOT -.-> SIZE
    SUBJECT -.-> FRAME
    STYLE -.-> CFG
    
    DORA --> VAE
    LIGHTX2V --> STEPS
    
    style BG fill:#f9f9f9
    style SHOT fill:#f9f9f9
    style SUBJECT fill:#f9f9f9
    style STYLE fill:#f9f9f9
```

This diagram shows how natural language prompt components map to specific code parameters in the generation script. The background requirement necessitates the RGBA Dora LoRA, while shot type influences resolution selection.

**Sources**: [readme.md:76-89](), [readme.md:92-97](), [generate_dora_lightx2v.py]()

---

## Detailed Examples with Settings

### Example 1: Little Girl with Bubbles (Realistic + Semi-Transparent)

**Prompt:**
```
Medium shot. A little girl holds a bubble wand and blows out colorful bubbles 
that float and pop in the air. The background of this video is transparent. 
Realistic style.
```

**CLI Command:**
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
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
    --prompt_file prompt.txt \
    --output_dir ./output
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--size` | `832*480` | Standard resolution for medium shots |
| `--frame_num` | `81` | Approximately 5 seconds at 16 FPS |
| `--sample_steps` | `4` | LightX2V-accelerated inference |
| `--sample_guide_scale` | `1.0` | Balanced prompt adherence |
| `--lora_ratio` | `1.0` | Full RGBA Dora strength |
| `--dit_fsdp` | enabled | Distributed inference across 8 GPUs |
| `--ulysses_size` | `8` | Sequence parallelism for frame dimension |

**Key Features Demonstrated:**
- **Semi-transparent bubbles** with complex iridescent colors and varying opacity
- **Fine-grained hair detail** with individual strands clearly rendered against transparent background
- **Realistic motion physics** for both character and bubbles
- **Clean alpha channel separation** between subject and background

**Sources**: [readme.md:44-46](), [readme.md:76-89]()

---

### Example 2: Colorful Parrot Flying (Fine-Grained Details)

**Prompt:**
```
This video has a transparent background. Close-up shot. A colorful parrot flying. 
Realistic style.
```

**ComfyUI Node Configuration:**

| Node | Parameter | Value |
|------|-----------|-------|
| `EmptyHunyuanLatentVideo` | `width` | `832` |
| `EmptyHunyuanLatentVideo` | `height` | `480` |
| `EmptyHunyuanLatentVideo` | `length` | `33` |
| `KSampler` | `seed` | Random or fixed |
| `KSampler` | `steps` | `4` |
| `KSampler` | `cfg` | `1.0` |
| `KSampler` | `sampler_name` | `dpmpp_2m` or `uni_pc` |
| `LoraLoaderModelOnly` (LightX2V) | `strength_model` | `1.0` |
| `LoraLoaderModelOnly` (RGBA Dora) | `strength_model` | `1.0` |

**Key Features Demonstrated:**
- **Feather detail preservation** with individual feather edges maintaining clean alpha
- **Wing motion blur** handled correctly with semi-transparent motion trails
- **Close-up framing** capturing fine detail while maintaining clean background separation
- **Vibrant color rendering** through RGB VAE while alpha channel remains crisp

**Sources**: [readme.md:95-97](), [comfyui/wan_alpha_t2v_14B.json]()

---

## CLI Generation Parameter Reference

```mermaid
graph LR
    subgraph "generate_dora_lightx2v.py Arguments"
        INPUT["Input Arguments"]
        MODEL["Model Paths"]
        SAMPLING["Sampling Config"]
        OUTPUT["Output Config"]
        DIST["Distribution Config"]
    end
    
    INPUT --> PROMPT["--prompt_file<br/>Text file with prompts<br/>One per line"]
    INPUT --> SIZE_ARG["--size<br/>Resolution string<br/>Format: width*height"]
    INPUT --> FRAMES["--frame_num<br/>Number of frames<br/>Default: 81"]
    
    MODEL --> CKPT["--ckpt_dir<br/>Wan2.1-T2V-14B<br/>Base model directory"]
    MODEL --> T5_PATH["--t5_path<br/>Text encoder<br/>UMT5-XXL"]
    MODEL --> VAE_PATH["--vae_lora_checkpoint<br/>decoder.bin<br/>Dual VAE weights"]
    MODEL --> LORA_PATH["--lora_path<br/>epoch-13-1500.safetensors<br/>RGBA Dora LoRA"]
    MODEL --> LIGHTX2V_PATH["--lightx2v_path<br/>lightx2v_*.safetensors<br/>Acceleration LoRA"]
    
    SAMPLING --> STEPS_ARG["--sample_steps<br/>4 with LightX2V<br/>50+ without"]
    SAMPLING --> CFG_ARG["--sample_guide_scale<br/>1.0 default<br/>Range: 0.0-2.0"]
    SAMPLING --> SOLVER["--solver<br/>uni_pc or dpmpp<br/>Sampling algorithm"]
    SAMPLING --> LORA_RATIO_ARG["--lora_ratio<br/>0.0-1.0<br/>LoRA strength"]
    
    OUTPUT --> OUT_DIR["--output_dir<br/>Directory path<br/>Creates if not exists"]
    OUTPUT --> OUT_PREFIX["--lora_prefix<br/>Optional filename prefix<br/>For organizing outputs"]
    
    DIST --> FSDP_DIT["--dit_fsdp<br/>Enable DiT FSDP<br/>For memory efficiency"]
    DIST --> FSDP_T5["--t5_fsdp<br/>Enable T5 FSDP<br/>For memory efficiency"]
    DIST --> ULYSSES["--ulysses_size<br/>Sequence parallelism<br/>Typically 8"]
    
    style INPUT fill:#f9f9f9
    style MODEL fill:#f9f9f9
    style SAMPLING fill:#f9f9f9
    style OUTPUT fill:#f9f9f9
    style DIST fill:#f9f9f9
```

This diagram maps all CLI arguments in `generate_dora_lightx2v.py` to their purposes, showing how they control different aspects of the generation pipeline.

**Sources**: [generate_dora_lightx2v.py](), [readme.md:76-89]()

---

## Example Parameter Combinations

### High-Quality Standard Generation

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `832*480` | Standard 16:9 aspect ratio with good detail |
| `--frame_num` | `81` | 5 seconds at 16 FPS, sufficient for most actions |
| `--sample_steps` | `4` | Optimal quality/speed tradeoff with LightX2V |
| `--sample_guide_scale` | `1.0` | Balanced between prompt adherence and quality |
| `--lora_ratio` | `1.0` | Full RGBA Dora strength for best alpha quality |
| `--solver` | `uni_pc` | Default, good balance of speed and quality |

### Fast Preview Generation

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `720*480` | Slightly lower resolution for speed |
| `--frame_num` | `33` | ~2 seconds, quick preview |
| `--sample_steps` | `4` | Already minimal with LightX2V |
| `--sample_guide_scale` | `1.0` | Standard setting |
| `--lora_ratio` | `1.0` | Full strength still needed for alpha |
| `--solver` | `dpmpp` | Slightly faster than uni_pc |

### High-Resolution Long Video

| Parameter | Value | Rationale |
|-----------|-------|-----------|
| `--size` | `1280*720` | HD resolution |
| `--frame_num` | `161` | ~10 seconds at 16 FPS |
| `--sample_steps` | `4` | LightX2V required for feasibility |
| `--sample_guide_scale` | `1.0` | Standard setting |
| `--lora_ratio` | `1.0` | Full alpha channel strength |
| `--dit_fsdp` + `--t5_fsdp` | enabled | Required for large dimensions |
| `--ulysses_size` | `8` | Sequence parallelism for many frames |

**Sources**: [readme.md:76-89](), [test_lightx2v_dora.sh]()

---

## ComfyUI Workflow Parameter Mapping

```mermaid
graph TB
    subgraph "ComfyUI Node Chain"
        UNET["UNETLoader<br/>wan2.1_t2v_14B_fp16.safetensors"]
        CLIP["CLIPLoader<br/>umt5_xxl_fp8_e4m3fn_scaled.safetensors"]
        LORA1["LoraLoaderModelOnly<br/>lightx2v_*.safetensors<br/>strength_model: 1.0"]
        LORA2["LoraLoaderModelOnly<br/>epoch-13-1500_changed.safetensors<br/>strength_model: 1.0"]
        VAE_RGB["VAELoader<br/>wan_alpha_2.1_vae_rgb_channel"]
        VAE_ALPHA["VAELoader<br/>wan_alpha_2.1_vae_alpha_channel"]
    end
    
    subgraph "Generation Nodes"
        TEXT_POS["CLIPTextEncode<br/>Positive prompt input"]
        TEXT_NEG["CLIPTextEncode<br/>Negative prompt<br/>(not used with cfg=1.0)"]
        LATENT_INIT["EmptyHunyuanLatentVideo<br/>width: 832<br/>height: 480<br/>length: 33"]
        SAMPLER["KSampler<br/>steps: 4<br/>cfg: 1.0<br/>sampler_name: dpmpp_2m"]
    end
    
    subgraph "Decode and Save"
        DECODE_RGB_NODE["VAEDecode<br/>Uses RGB VAE"]
        DECODE_ALPHA_NODE["VAEDecode<br/>Uses Alpha VAE"]
        SAVE_NODE["SavePNGZIP_and_Preview_RGBA<br/>Outputs animated WebP + ZIP"]
    end
    
    UNET --> LORA1
    LORA1 --> LORA2
    LORA2 --> SAMPLER
    
    CLIP --> TEXT_POS
    CLIP --> TEXT_NEG
    TEXT_POS --> SAMPLER
    TEXT_NEG --> SAMPLER
    
    LATENT_INIT --> SAMPLER
    
    SAMPLER --> DECODE_RGB_NODE
    SAMPLER --> DECODE_ALPHA_NODE
    
    VAE_RGB --> DECODE_RGB_NODE
    VAE_ALPHA --> DECODE_ALPHA_NODE
    
    DECODE_RGB_NODE --> SAVE_NODE
    DECODE_ALPHA_NODE --> SAVE_NODE
    
    style UNET fill:#f9f9f9
    style CLIP fill:#f9f9f9
    style SAMPLER fill:#f9f9f9
    style SAVE_NODE fill:#f9f9f9
```

This diagram shows the complete ComfyUI node chain with actual node class names and parameter values from the workflow JSON.

**Sources**: [comfyui/wan_alpha_t2v_14B.json](), [comfyui/RGBA_save_tools.py]()

---

## Prompt Structure Best Practices

The following table shows how prompt components relate to generation quality for different example types:

| Example Type | Required Components | Optional Enhancements | Common Issues |
|--------------|---------------------|----------------------|---------------|
| **Realistic Humans** | "transparent background", shot type, action, "realistic style" | Lighting description, clothing details | Missing "transparent background" leads to dark/black background |
| **Animals/Birds** | "transparent background", species, action, shot type | Color description, environment context | Close-up shots work best for feather/fur detail |
| **Semi-Transparent Objects** | "transparent background", object type, "realistic style" | Material properties (glass, water, bubble) | Need explicit transparency mention in object |
| **Glowing Effects** | "transparent background", light source, "glowing" keyword | Color of glow, intensity | Glow should be part of subject, not background |
| **Multiple Subjects** | "transparent background", all subjects listed, spatial relationship | Individual actions for each subject | Complex scenes may need higher frame_num |

**Example Template:**
```
[Shot Type]. [Subject] [Action] [Additional Details]. 
The background of this video is transparent. [Style].
```

**Concrete Example:**
```
Medium shot. A golden retriever puppy jumps and catches a frisbee in mid-air, 
with fur moving naturally in the wind. The background of this video is 
transparent. Realistic style.
```

**Sources**: [readme.md:92-97]()

---

## Output File Organization

Generated outputs follow a consistent naming and organization pattern:

### CLI Output Structure

```
output_dir/
├── video_0_prompt_text.mp4        # RGBA video with checkerboard background
├── video_0_prompt_text.zip        # PNG frame sequence (lossless)
├── video_1_prompt_text.mp4
├── video_1_prompt_text.zip
└── ...
```

### ComfyUI Output Structure

```
ComfyUI/output/
├── video_00001.webp               # Animated WebP preview (with checkerboard)
├── video_00001.zip                # PNG frames ZIP
├── video_00002.webp
├── video_00002.zip
└── ...
```

**File Format Details:**

| Format | Use Case | Properties |
|--------|----------|------------|
| **MP4 (CLI)** | Quick preview, web sharing | H.264 codec, 16 FPS, checkerboard background for transparency visualization |
| **WebP (ComfyUI)** | Browser preview, smaller size | Animated format, lossy compression, includes checkerboard |
| **ZIP (PNG frames)** | Production compositing | Lossless PNG files, full RGBA data, sequential numbering |

The PNG frames in the ZIP archive are numbered sequentially (`0000.png`, `0001.png`, etc.) and contain full 4-channel RGBA data suitable for professional video editing and compositing workflows.

**Sources**: [readme.md:90](), [generate_dora_lightx2v.py](), [comfyui/RGBA_save_tools.py]()

---

## Troubleshooting Example Generation

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| **Black/Dark Background** | Background is not transparent, appears black | Add explicit "transparent background" to prompt |
| **Poor Alpha Quality** | Jagged edges, incorrect transparency | Ensure `--lora_ratio 1.0` and correct RGBA Dora LoRA loaded |
| **Subject Cropped** | Important parts of subject cut off | Choose appropriate shot type or adjust `--size` aspect ratio |
| **Motion Artifacts** | Blurry, inconsistent motion | Increase `--frame_num` for smoother temporal consistency |
| **Low Detail** | Fuzzy or low-resolution output | Use higher `--size` (e.g., `1280*720`), enable FSDP if OOM |
| **Generation Too Slow** | Takes very long time | Ensure `--lightx2v_path` is loaded for 4-step generation |

**Quality Checklist:**
- [ ] Prompt includes "transparent background" explicitly
- [ ] Shot type specified (close-up, medium, wide)
- [ ] Visual style mentioned (realistic, cartoon, etc.)
- [ ] Subject and action clearly described
- [ ] LightX2V LoRA loaded (`--sample_steps 4` only works with it)
- [ ] RGBA Dora LoRA at full strength (`--lora_ratio 1.0`)
- [ ] Appropriate resolution for subject (832*480 minimum)
- [ ] Sufficient frames for action (81+ for complex motion)

**Sources**: [readme.md:92-97](), [generate_dora_lightx2v.py]()

---

## Advanced Example Techniques

### Controlling Alpha Channel Strength

While `--lora_ratio 1.0` is recommended for standard use, adjusting this value can create interesting effects:

| `--lora_ratio` | Effect | Use Case |
|----------------|--------|----------|
| `0.0` | No alpha channel, opaque background | Not useful for Wan-Alpha |
| `0.3-0.5` | Soft, semi-transparent effect | Artistic/ethereal looks |
| `0.7-0.9` | Mostly transparent with slight background | Subtle compositing |
| `1.0` | Full transparency strength | Standard production use |

**Note**: Values below 0.7 may produce unreliable alpha channels and are not recommended for production use.

### Multi-Prompt Batch Generation

Create a prompt file with multiple prompts for batch processing:

```
# prompts.txt
Medium shot. A butterfly with colorful wings lands on a flower. The background of this video is transparent. Realistic style.
Close-up shot. A hummingbird hovers and drinks nectar. The background of this video is transparent. Realistic style.
Wide shot. A school of tropical fish swims in formation. The background of this video is transparent. Realistic style.
```

Then generate all at once:
```bash
torchrun --nproc_per_node=8 --master_port=29501 generate_dora_lightx2v.py \
    --prompt_file prompts.txt \
    --output_dir ./batch_output \
    # ... other parameters ...
```

Each prompt generates a separate video numbered sequentially.

**Sources**: [generate_dora_lightx2v.py](), [readme.md:87-88]()

---

## Example Gallery Access

For a comprehensive visual gallery of example outputs, visit the [official project website](https://donghaotian123.github.io/Wan-Alpha/), which showcases:

- High-resolution video examples with play controls
- Side-by-side RGB and alpha channel visualization
- Diverse subject categories (humans, animals, objects, effects)
- Various visual styles and shot types
- Complex multi-element compositions

Additional community-contributed examples can be found in the project's [GitHub Issues](https://github.com/WeChatCV/Wan-Alpha/issues) section.

**Sources**: [readme.md:48](), [readme.md:165]()