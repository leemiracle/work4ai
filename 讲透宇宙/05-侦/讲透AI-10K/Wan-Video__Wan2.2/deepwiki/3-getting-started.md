<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 3 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This guide covers the initial setup and basic usage of the Wan2.2 video generation system. It walks you through installation, model download, and running your first video generation.

For detailed installation instructions including dependency requirements, see [Installation](#3.1). For comprehensive usage examples and parameter descriptions, see [Basic Usage](#3.2) and [Usage Guide](#4).

---

## Prerequisites

Before starting, ensure you have:
- Python 3.8 or higher
- PyTorch 2.4.0 or higher
- CUDA-compatible GPU (minimum 24GB VRAM for TI2V-5B, 80GB for MoE models on single GPU)
- Git for cloning the repository

**Sources:** [README.md:84-97]()

---

## Installation Workflow

```mermaid
graph TD
    Start["User Workstation"]
    Clone["git clone<br/>Wan-Video/Wan2.2"]
    RepoDir["Wan2.2/<br/>Local Directory"]
    
    BaseReq["pip install -r<br/>requirements.txt"]
    BasePkg["Base Dependencies:<br/>torch>=2.4.0<br/>flash_attn<br/>transformers<br/>diffusers"]
    
    S2VCheck{"Need S2V<br/>generation?"}
    S2VReq["pip install -r<br/>requirements_s2v.txt"]
    S2VPkg["S2V Dependencies:<br/>cosyvoice<br/>funasr<br/>onnxruntime"]
    
    AnimCheck{"Need Animation<br/>generation?"}
    AnimReq["Additional packages for<br/>animate preprocessing"]
    AnimPkg["Animation Dependencies:<br/>SAM-2<br/>insightface<br/>dwpose"]
    
    Ready["Environment Ready<br/>Proceed to Model Download"]
    
    Start --> Clone
    Clone --> RepoDir
    RepoDir --> BaseReq
    BaseReq --> BasePkg
    BasePkg --> S2VCheck
    
    S2VCheck -->|Yes| S2VReq
    S2VCheck -->|No| AnimCheck
    S2VReq --> S2VPkg
    S2VPkg --> AnimCheck
    
    AnimCheck -->|Yes| AnimReq
    AnimCheck -->|No| Ready
    AnimReq --> AnimPkg
    AnimPkg --> Ready
```

**Installation Steps:**

1. **Clone Repository**
   ```bash
   git clone https://github.com/Wan-Video/Wan2.2.git
   cd Wan2.2
   ```

2. **Install Base Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   
   The base `requirements.txt` includes core packages: PyTorch, flash_attn, transformers, diffusers, and other essential libraries.

3. **Install Task-Specific Dependencies** (Optional)
   - For Speech-to-Video (S2V): `pip install -r requirements_s2v.txt`
   - For Animation tasks: Additional preprocessing dependencies (SAM-2, InsightFace, DWPose)

**Sources:** [README.md:84-97]()

---

## Model Download

Wan2.2 provides five model variants, each optimized for specific generation tasks. Models are hosted on both Hugging Face and ModelScope.

### Available Models

| Model ID | Parameters | Architecture | Resolution Support | Primary Use Case |
|----------|-----------|--------------|-------------------|-----------------|
| `Wan2.2-T2V-A14B` | 27B total, 14B active | MoE | 480P, 720P | Text-to-Video generation |
| `Wan2.2-I2V-A14B` | 27B total, 14B active | MoE | 480P, 720P | Image-to-Video generation |
| `Wan2.2-TI2V-5B` | 5B | Dense | 720P@24fps | Text+Image-to-Video (consumer GPU) |
| `Wan2.2-S2V-14B` | 27B total, 14B active | MoE | 480P, 720P | Speech-to-Video (lip-sync) |
| `Wan2.2-Animate-14B` | 27B total, 14B active | MoE | 480P, 720P | Character animation/replacement |

### Download Methods

**Using Hugging Face CLI:**
```bash
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.2-T2V-A14B --local-dir ./Wan2.2-T2V-A14B
```

**Using ModelScope CLI:**
```bash
pip install modelscope
modelscope download Wan-AI/Wan2.2-T2V-A14B --local_dir ./Wan2.2-T2V-A14B
```

Replace `Wan2.2-T2V-A14B` with your desired model identifier from the table above.

**Sources:** [README.md:100-126]()

---

## Basic Generation Workflow

```mermaid
graph LR
    User["User Command"]
    CLI["generate.py<br/>CLI Entry Point"]
    
    ConfigLoad["WAN_CONFIGS<br/>Load task config"]
    ArgParse["parse_args()<br/>Argument validation"]
    
    PipeSelect{"Task Type"}
    T2VPipe["wan.WanT2V"]
    I2VPipe["wan.WanI2V"]
    TI2VPipe["wan.WanTI2V"]
    S2VPipe["wan.WanS2V"]
    AnimPipe["wan.WanAnimate"]
    
    ModelLoad["Load Models:<br/>T5Encoder<br/>WanModel (DiT)<br/>VAE"]
    
    Generate["pipeline.generate()<br/>Diffusion sampling"]
    Save["save_video()<br/>Output MP4"]
    
    User --> CLI
    CLI --> ConfigLoad
    CLI --> ArgParse
    ConfigLoad --> PipeSelect
    ArgParse --> PipeSelect
    
    PipeSelect -->|"--task t2v-A14B"| T2VPipe
    PipeSelect -->|"--task i2v-A14B"| I2VPipe
    PipeSelect -->|"--task ti2v-5B"| TI2VPipe
    PipeSelect -->|"--task s2v-14B"| S2VPipe
    PipeSelect -->|"--task animate-14B"| AnimPipe
    
    T2VPipe --> ModelLoad
    I2VPipe --> ModelLoad
    TI2VPipe --> ModelLoad
    S2VPipe --> ModelLoad
    AnimPipe --> ModelLoad
    
    ModelLoad --> Generate
    Generate --> Save
```

### Command Structure

All generation tasks use the `generate.py` script with task-specific parameters:

```bash
python generate.py \
    --task <task_id> \
    --size <resolution> \
    --ckpt_dir <model_path> \
    [--prompt <text>] \
    [--image <image_path>] \
    [--audio <audio_path>] \
    [task-specific options] \
    [optimization options]
```

**Core Parameters:**
- `--task`: Task identifier (e.g., `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B`)
- `--size`: Output resolution (e.g., `1280*720` for 720P)
- `--ckpt_dir`: Path to downloaded model directory
- `--prompt`: Text description (required for T2V, I2V, TI2V, S2V)
- `--image`: Input image path (required for I2V, optional for TI2V, required for S2V)
- `--audio`: Input audio path (required for S2V)

**Sources:** [README.md:128-352](), [generate.py:1-50]()

---

## Quick Start Examples

### Text-to-Video (T2V-A14B)

```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Requirements:** 80GB VRAM (single GPU) or use multi-GPU setup
**Output:** 720P video (~5 seconds, 24fps)

**Sources:** [README.md:139-141]()

---

### Image-to-Video (I2V-A14B)

```bash
python generate.py \
    --task i2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-I2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --image examples/i2v_input.JPG \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard."
```

**Note:** The `--size` parameter represents the output area; aspect ratio follows the input image.

**Sources:** [README.md:189-192]()

---

### Text-Image-to-Video (TI2V-5B) - Consumer GPU

```bash
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Requirements:** 24GB VRAM (e.g., RTX 4090)
**Special Note:** TI2V-5B uses 720P resolution of `1280*704` or `704*1280` (not standard 1280*720)

**Sources:** [README.md:220-223]()

---

## Memory Optimization Options

For systems with limited VRAM, the following flags reduce memory usage:

| Flag | Effect | Typical Savings |
|------|--------|-----------------|
| `--offload_model True` | Offload models to CPU when not in use | ~40-50% VRAM |
| `--convert_model_dtype` | Convert to config.param_dtype (typically BF16) | ~50% VRAM |
| `--t5_cpu` | Keep T5 encoder on CPU | ~15GB VRAM |

**Example with all optimizations:**
```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Your prompt here"
```

**Sources:** [README.md:145-146]()

---

## Multi-GPU Acceleration

For faster inference, use PyTorch distributed training with FSDP and Ulysses sequence parallelism:

```bash
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Your prompt here"
```

**Multi-GPU Parameters:**
- `torchrun --nproc_per_node=N`: Launch N processes (one per GPU)
- `--dit_fsdp`: Shard DiT model across GPUs using FSDP
- `--t5_fsdp`: Shard T5 encoder across GPUs using FSDP
- `--ulysses_size N`: Split sequence dimension across N GPUs

For detailed multi-GPU configuration, see [Multi-GPU Inference](#4.3).

**Sources:** [README.md:148-155]()

---

## Computational Requirements

The following table shows typical runtime and memory usage for different models and GPU configurations:

### Single-GPU Performance (720P, 50 steps)

| Model | GPU | Time (s) | Peak VRAM (GB) | Optimization Flags |
|-------|-----|----------|----------------|-------------------|
| T2V-A14B | H100 | ~120 | 80 | `--offload_model --convert_model_dtype` |
| I2V-A14B | H100 | ~120 | 80 | `--offload_model --convert_model_dtype` |
| TI2V-5B | RTX 4090 | ~540 | 24 | `--offload_model --convert_model_dtype --t5_cpu` |

### Multi-GPU Performance (720P, 50 steps, 8x GPUs)

| Model | GPU | Time (s) | Peak VRAM per GPU (GB) | Configuration |
|-------|-----|----------|------------------------|---------------|
| T2V-A14B | H100 | ~30 | 30 | `--dit_fsdp --t5_fsdp --ulysses_size 8` |
| I2V-A14B | H100 | ~30 | 30 | `--dit_fsdp --t5_fsdp --ulysses_size 8` |

**Note:** FlashAttention3 is automatically used on Hopper architecture GPUs (H100) for additional acceleration.

**Sources:** [README.md:355-370]()

---

## Output Files

Generated videos are saved to the current directory with naming pattern:

```
{task}_{timestamp}_{additional_info}.mp4
```

For Speech-to-Video tasks with `--enable_tts`, both video and audio files are generated:
- `s2v_14B_{timestamp}_video.mp4` - Video without audio
- `s2v_14B_{timestamp}_audio.wav` - Generated audio
- `s2v_14B_{timestamp}_final.mp4` - Video with merged audio

**Sources:** [wan/utils/video.py:1-50]()

---

## Next Steps

- **[Installation](#3.1)** - Detailed dependency setup and environment configuration
- **[Basic Usage](#3.2)** - Comprehensive parameter descriptions and advanced examples
- **[Video Generation Tasks](#4.1)** - Task-specific guides for T2V, I2V, TI2V, S2V, and Animation
- **[Prompt Extension](#4.2)** - Enhance prompts using Dashscope API or local Qwen models
- **[Multi-GPU Inference](#4.3)** - Detailed distributed computing setup

**Sources:** [README.md:1-438]()

---

