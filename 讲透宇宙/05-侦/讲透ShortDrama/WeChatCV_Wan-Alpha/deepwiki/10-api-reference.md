<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 10 API Reference · fetched 2026-11-12 -->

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

