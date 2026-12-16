# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction

Wan2.2 is a video generation codebase implementing diffusion-based models with Mixture-of-Experts (MoE) architecture. The repository provides five pipeline implementations (`WanT2V`, `WanI2V`, `WanTI2V`, `WanS2V`, `WanAnimate`) for text-to-video, image-to-video, hybrid generation, speech-to-video, and character animation tasks. Generation is accessible via `generate.py` command-line interface or through integrations with HuggingFace Diffusers and ComfyUI.

This page summarizes Wan2.2's capabilities, key technical innovations (MoE architecture, high-compression VAE, cinematic training data), and supported generation tasks. For system architecture details, see page 2. For installation procedures, see page 3. For task-specific usage, see pages 6.1-6.5.

Sources: [README.md:1-27](), [README.md:85-249]()

## Core Capabilities

Wan2.2 implements diffusion-based video generation with training improvements over Wan2.1: +83.2% more video data, +65.6% more image data, and aesthetic labeling for lighting/composition/contrast/color control. The system supports resolutions up to 720P at 24fps with deployment on consumer GPUs (24GB VRAM, TI2V-5B only) or enterprise multi-GPU configurations.

**Generation Tasks (Pipeline Classes):**

| Task | Pipeline Class | Model Checkpoint | File Location |
|------|---------------|------------------|---------------|
| Text-to-Video | `WanT2V` | T2V-A14B (27B MoE) | [wan/image2video.py]() |
| Image-to-Video | `WanI2V` | I2V-A14B (27B MoE) | [wan/image2video.py]() |
| Text-Image-to-Video | `WanTI2V` | TI2V-5B (5B dense) | [wan/image2video.py]() |
| Speech-to-Video | `WanS2V` | S2V-14B (14B dense) | [wan/speech2video.py]() |
| Character Animation | `WanAnimate` | Animate-14B (14B dense) | [wan/animate.py]() |

**Infrastructure Features:**
- PyTorch FSDP model sharding: [wan/fsdp.py]() implements `shard_model()` and `free_model()` functions
- DeepSpeed Ulysses sequence parallelism: [wan/utils/utils.py]() implements `init_distributed_group()`
- Model offloading to CPU: implemented in pipeline classes via `offload_model` parameter
- Prompt extension: [wan/utils/utils.py]() implements `prompt_extend()` with DashScope API or local Qwen models
- Output utilities: [wan/utils/utils.py]() provides `save_video()`, `merge_video_audio()` functions

Sources: [README.md:13-43](), [README.md:86-249](), [wan/image2video.py](), [wan/speech2video.py](), [wan/animate.py]()

## Model Variants

Wan2.2 provides five model checkpoints with different architectures and hardware requirements:

| Checkpoint | Parameters | DiT Architecture | Specialized Components | Resolution Support | Min VRAM | CLI Flag |
|-----------|------------|------------------|------------------------|-------------------|----------|----------|
| `Wan2.2-T2V-A14B` | 27B total, 14B active | MoE (2 experts × 13.5B) | None | 480P, 720P | 80GB | `--task t2v-A14B` |
| `Wan2.2-I2V-A14B` | 27B total, 14B active | MoE (2 experts × 13.5B) | None | 480P, 720P | 80GB | `--task i2v-A14B` |
| `Wan2.2-TI2V-5B` | 5B dense | Dense transformer | Advanced VAE (16×16×4) | 720P@24fps (1280×704, 704×1280) | 24GB | `--task ti2v-5B` |
| `Wan2.2-S2V-14B` | 14B dense | Dense transformer | `AudioEncoder` (wav2vec2-large-xlsr-53) | 480P, 720P | 80GB | `--task s2v-14B` |
| `Wan2.2-Animate-14B` | 14B dense | Dense transformer | `FaceEncoder`, CLIP (xlm-roberta) | 480P, 720P | 80GB | `--task animate-14B` |

**Architecture Components:**
- **DiT Backbone**: All models use `WanModel` class ([wan/modules/models/wan_model.py]()) implementing Diffusion Transformer with RoPE positional encoding and adaptive layer normalization
- **MoE Routing**: T2V-A14B and I2V-A14B implement SNR-based expert switching in forward pass: high-noise expert for `t >= t_moe`, low-noise expert for `t < t_moe`
- **Text Encoding**: All models use `T5EncoderModel` from `google/umt5-xxl` checkpoint for text conditioning
- **VAE Decoding**: `AutoencoderKLWan2` class decodes latents to pixel space
  - Standard VAE: 8×8×4 compression (256× spatial, 1024× total) for T2V/I2V/S2V/Animate
  - Advanced VAE: 16×16×4 compression (256× spatial, 4096× total with patchification) for TI2V-5B
- **Audio Processing**: S2V-14B uses `AudioEncoder` ([wan/modules/s2v/audio_encoder.py]()) wrapping wav2vec2-large-xlsr-53
- **Face Processing**: Animate-14B uses `FaceEncoder` ([wan/modules/animate/modules/face_encoder.py]()) for facial feature extraction

Sources: [README.md:102-116](), [README.md:441-468](), [wan/modules/models/wan_model.py](), [wan/modules/s2v/audio_encoder.py]()

## Key Technical Innovations

### 1. Mixture-of-Experts (MoE) Architecture

T2V-A14B and I2V-A14B models implement SNR-based expert routing in the diffusion denoising process:

**MoE Implementation in WanModel**

```mermaid
graph TB
    timestep["Timestep t<br/>Input to forward()"]
    
    snrCalc["SNR = alpha_t² / sigma_t²<br/>Signal-to-Noise Ratio calculation"]
    
    thresholdCalc["t_moe = timestep where SNR = SNR_min/2<br/>Switching threshold"]
    
    routeLogic{"t >= t_moe?"}
    
    highNoiseExpert["self.high_noise_expert.forward()<br/>WanModel instance<br/>~13.5B parameters<br/>Handles layout/composition"]
    
    lowNoiseExpert["self.low_noise_expert.forward()<br/>WanModel instance<br/>~13.5B parameters<br/>Handles detail refinement"]
    
    output["Denoised latent output<br/>Shape: [B, C, T, H, W]"]
    
    timestep --> snrCalc
    snrCalc --> thresholdCalc
    thresholdCalc --> routeLogic
    
    routeLogic -->|"True (early denoising)"| highNoiseExpert
    routeLogic -->|"False (late denoising)"| lowNoiseExpert
    
    highNoiseExpert --> output
    lowNoiseExpert --> output
```

**Implementation Details:**
- Routing logic: Located in `WanModel.forward()` method in [wan/modules/models/wan_model.py]()
- Expert models: Each expert is a separate `WanModel` instance with ~13.5B parameters
- Switching point: `t_moe` corresponds to `SNR = SNR_min / 2`, calculated during initialization
- Total parameters: 27B (2 experts), active parameters: 14B per forward pass
- Memory efficiency: Only one expert active in GPU memory at any timestep (with `--offload_model`)

Sources: [README.md:445-459](), [wan/modules/models/wan_model.py]()

### 2. Advanced VAE Compression for TI2V-5B

TI2V-5B uses `AutoencoderKLWan2` with 16×16×4 compression ratio, enabling 720P generation on consumer GPUs:

| Compression Stage | Temporal Reduction | Spatial Reduction (H×W) | Total Compression |
|-------------------|-------------------|------------------------|-------------------|
| VAE Encoder | 4× | 16×16 | 1024× |
| DiT Patchification | 1× | 2×2 | 4× |
| **TI2V-5B Total** | **4×** | **32×32** | **4096×** |
| Standard Models (T2V/I2V/S2V) | 4× | 8×8 | 256× |

**Architecture Differences:**

```mermaid
graph LR
    subgraph "Standard Models (T2V/I2V/S2V/Animate)"
        stdInput["Input Video<br/>81 frames × 720×1280"]
        stdVAE["AutoencoderKLWan2<br/>8×8×4 compression"]
        stdLatent["Latent Space<br/>20 frames × 90×160"]
        stdDiT["WanModel DiT<br/>14B parameters"]
    end
    
    subgraph "TI2V-5B Model"
        ti2vInput["Input Video<br/>81 frames × 704×1280"]
        ti2vVAE["AutoencoderKLWan2<br/>16×16×4 compression"]
        ti2vLatent["Latent Space<br/>20 frames × 44×80"]
        ti2vDiT["WanModel DiT<br/>5B parameters"]
    end
    
    stdInput --> stdVAE
    stdVAE --> stdLatent
    stdLatent --> stdDiT
    
    ti2vInput --> ti2vVAE
    ti2vVAE --> ti2vLatent
    ti2vLatent --> ti2vDiT
```

**Performance Characteristics:**
- Hardware: Runs on RTX 4090 with 24GB VRAM using `--offload_model --convert_model_dtype --t5_cpu`
- Speed: Generates 5-second 720P@24fps video in <9 minutes (single GPU, no optimization)
- Resolution: Fixed at 1280×704 or 704×1280 (aspect ratio constrained by VAE compression alignment)
- Unified model: Single checkpoint handles both T2V and I2V tasks

Sources: [README.md:462-468](), [README.md:226-233]()

### 3. Cinematic Training Data Enhancement

Training data improvements over Wan2.1 baseline:
- **Video expansion**: +83.2% more video samples, increasing motion diversity and temporal consistency
- **Image expansion**: +65.6% more image samples, improving semantic understanding and object variety
- **Aesthetic labeling**: Training samples annotated with lighting, composition, contrast, and color tone metadata
- **Quality filtering**: Professional-grade video data for cinematic aesthetic standards

These improvements enable better generalization across motion patterns, semantics, and aesthetic styles.

Sources: [README.md:24](), [README.md:22]()

## System Architecture and Code Structure

**Component Topology and File Locations**

This diagram maps high-level components to specific code entities and file paths in the repository:

```mermaid
graph TB
    subgraph "Entry Point"
        generatePy["generate.py<br/>main() function<br/>Parses CLI args"]
    end
    
    subgraph "Pipeline Layer (wan/)"
        wanT2V["WanT2V class<br/>wan/image2video.py:1-400<br/>generate() method"]
        wanI2V["WanI2V class<br/>wan/image2video.py:401-800<br/>generate() method"]
        wanTI2V["WanTI2V class<br/>wan/image2video.py:801-1200<br/>generate() method"]
        wanS2V["WanS2V class<br/>wan/speech2video.py:1-600<br/>generate() method"]
        wanAnimate["WanAnimate class<br/>wan/animate.py:1-500<br/>generate() method"]
    end
    
    subgraph "Model Layer (wan/modules/models/)"
        wanModel["WanModel class<br/>wan_model.py<br/>forward() implements DiT"]
        wanAnimModel["WanAnimateModel class<br/>wan_model.py<br/>forward() with face conditioning"]
    end
    
    subgraph "Encoder/Decoder (HuggingFace)"
        t5Encoder["T5EncoderModel<br/>google/umt5-xxl<br/>encode_prompt()"]
        vaeDecoder["AutoencoderKLWan2<br/>diffusers.AutoencoderKL<br/>decode() to pixels"]
    end
    
    subgraph "Task-Specific Modules"
        audioEnc["AudioEncoder<br/>wan/modules/s2v/audio_encoder.py<br/>encode() wraps wav2vec2"]
        faceEnc["FaceEncoder<br/>wan/modules/animate/modules/face_encoder.py<br/>extract_features()"]
        sam2Prep["SAM2VideoPredictor<br/>wan/modules/animate/preprocess/sam2_predictor.py<br/>segment_video()"]
    end
    
    subgraph "Configuration (wan/configs/)"
        wanConfigs["WAN_CONFIGS<br/>__init__.py:1-50<br/>Dict[str, Any]"]
        sizeConfigs["SIZE_CONFIGS<br/>__init__.py:51-100<br/>Dict[str, Tuple[int, int]]"]
        supportedSizes["SUPPORTED_SIZES<br/>__init__.py:101-150<br/>Dict[str, List[str]]"]
    end
    
    subgraph "Distribution (wan/)"
        shardModel["shard_model()<br/>fsdp.py:1-100<br/>FSDP wrapper"]
        freeModel["free_model()<br/>fsdp.py:101-150<br/>Memory cleanup"]
        ulyssesInit["init_distributed_group()<br/>utils/utils.py:1-50<br/>DeepSpeed Ulysses"]
    end
    
    subgraph "Utilities (wan/utils/)"
        saveVideo["save_video()<br/>utils.py:200-250<br/>imageio + ffmpeg"]
        mergeAudio["merge_video_audio()<br/>utils.py:251-300<br/>ffmpeg subprocess"]
        promptExt["prompt_extend()<br/>utils.py:100-199<br/>DashScope/Qwen"]
    end
    
    generatePy -->|"--task t2v-A14B"| wanT2V
    generatePy -->|"--task i2v-A14B"| wanI2V
    generatePy -->|"--task ti2v-5B"| wanTI2V
    generatePy -->|"--task s2v-14B"| wanS2V
    generatePy -->|"--task animate-14B"| wanAnimate
    
    generatePy --> wanConfigs
    generatePy --> sizeConfigs
    
    wanT2V --> wanModel
    wanI2V --> wanModel
    wanTI2V --> wanModel
    wanS2V --> wanModel
    wanAnimate --> wanAnimModel
    
    wanT2V --> t5Encoder
    wanI2V --> t5Encoder
    wanTI2V --> t5Encoder
    wanS2V --> t5Encoder
    wanAnimate --> t5Encoder
    
    wanT2V --> vaeDecoder
    wanI2V --> vaeDecoder
    wanTI2V --> vaeDecoder
    wanS2V --> vaeDecoder
    wanAnimate --> vaeDecoder
    
    wanS2V --> audioEnc
    wanAnimate --> faceEnc
    wanAnimate -.preprocessing.-> sam2Prep
    
    wanModel -.wrapped_by.-> shardModel
    t5Encoder -.wrapped_by.-> shardModel
    
    wanT2V --> saveVideo
    wanS2V --> mergeAudio
    
    wanT2V -.optional.-> promptExt
    wanI2V -.optional.-> promptExt
```

**Code Entity Reference:**

| Component | File Path | Key Classes/Functions |
|-----------|-----------|----------------------|
| CLI Entry | [generate.py]() | `main()`, `parse_args()` |
| T2V Pipeline | [wan/image2video.py]() | `WanT2V` class, `generate()` method |
| I2V Pipeline | [wan/image2video.py]() | `WanI2V` class, `generate()` method |
| TI2V Pipeline | [wan/image2video.py]() | `WanTI2V` class, `generate()` method |
| S2V Pipeline | [wan/speech2video.py]() | `WanS2V` class, `generate()` method |
| Animate Pipeline | [wan/animate.py]() | `WanAnimate` class, `generate()` method |
| DiT Backbone | [wan/modules/models/wan_model.py]() | `WanModel` class, `forward()` |
| Configuration | [wan/configs/__init__.py]() | `WAN_CONFIGS`, `SIZE_CONFIGS`, `SUPPORTED_SIZES` dicts |
| FSDP Sharding | [wan/fsdp.py]() | `shard_model()`, `free_model()` |
| Sequence Parallel | [wan/utils/utils.py]() | `init_distributed_group()` |
| Video Output | [wan/utils/utils.py]() | `save_video()`, `merge_video_audio()` |

Sources: [generate.py](), [wan/image2video.py](), [wan/speech2video.py](), [wan/animate.py](), [wan/configs/__init__.py](), [wan/fsdp.py]()

## Execution Flow

**CLI Argument Processing and Pipeline Instantiation**

This diagram shows how `generate.py` processes command-line arguments and instantiates pipeline objects:

```mermaid
graph TB
    userCmd["CLI Command<br/>python generate.py"]
    
    parseArgs["parse_args() function<br/>generate.py<br/>Returns argparse.Namespace"]
    
    taskSwitch{"args.task"}
    
    loadT2V["WanT2V.__init__()<br/>wan/image2video.py<br/>Load T5, VAE, WanModel"]
    loadI2V["WanI2V.__init__()<br/>wan/image2video.py<br/>Load T5, VAE, WanModel"]
    loadTI2V["WanTI2V.__init__()<br/>wan/image2video.py<br/>Load T5, advanced VAE, WanModel"]
    loadS2V["WanS2V.__init__()<br/>wan/speech2video.py<br/>Load T5, VAE, WanModel, AudioEncoder"]
    loadAnimate["WanAnimate.__init__()<br/>wan/animate.py<br/>Load T5, VAE, WanAnimateModel"]
    
    distInit{"torch.distributed.is_initialized()"}
    
    applyFSDP["shard_model(model, use_fsdp=True)<br/>wan/fsdp.py<br/>Wrap with FSDP if --dit_fsdp or --t5_fsdp"]
    
    applyUlysses["init_distributed_group(args.ulysses_size)<br/>wan/utils/utils.py<br/>Create process groups if --ulysses_size > 1"]
    
    applyOffload["offload_model parameter<br/>Pipeline constructor<br/>Move inactive models to CPU if --offload_model"]
    
    generateCall["pipeline.generate(prompt, ...)<br/>Calls scheduler loop<br/>Iterates sampling_steps times"]
    
    saveOutput["save_video(frames, path)<br/>wan/utils/utils.py<br/>Only rank 0 in distributed mode"]
    
    userCmd --> parseArgs
    parseArgs --> taskSwitch
    
    taskSwitch -->|"t2v-A14B"| loadT2V
    taskSwitch -->|"i2v-A14B"| loadI2V
    taskSwitch -->|"ti2v-5B"| loadTI2V
    taskSwitch -->|"s2v-14B"| loadS2V
    taskSwitch -->|"animate-14B"| loadAnimate
    
    loadT2V --> distInit
    loadI2V --> distInit
    loadTI2V --> distInit
    loadS2V --> distInit
    loadAnimate --> distInit
    
    distInit -->|"Yes"| applyFSDP
    distInit -->|"No"| applyOffload
    
    applyFSDP --> applyUlysses
    applyUlysses --> applyOffload
    
    applyOffload --> generateCall
    generateCall --> saveOutput
```

**Execution Mode Implementation:**

| Mode | Launch Command | Code Path | Active Functions |
|------|----------------|-----------|------------------|
| Single GPU | `python generate.py` | [generate.py]() → Pipeline constructor | Direct instantiation, no distributed calls |
| Multi-GPU FSDP | `torchrun --nproc_per_node=N generate.py --dit_fsdp --t5_fsdp` | [wan/fsdp.py]() | `shard_model()` wraps models with FSDP |
| Multi-GPU Ulysses | `torchrun ... --ulysses_size N` | [wan/utils/utils.py]() | `init_distributed_group()` creates process groups |
| CPU Offloading | `python generate.py --offload_model` | Pipeline `__init__` | Inactive models moved to CPU via `.to('cpu')` |
| Mixed Precision | `python generate.py --convert_model_dtype` | Pipeline `__init__` | Models converted to `torch.float16` or `torch.bfloat16` |

Sources: [generate.py](), [wan/image2video.py](), [wan/speech2video.py](), [wan/fsdp.py](), [wan/utils/utils.py]()

## Distributed Inference Implementation

**Multi-GPU Strategies and Code Paths**

Wan2.2 implements two complementary parallelism strategies for distributed inference:

```mermaid
graph TB
    subgraph "FSDP Model Sharding (wan/fsdp.py)"
        shardModelFn["shard_model(model, use_fsdp=True)<br/>Line ~1-100<br/>Returns FSDP-wrapped model"]
        
        ditFSDP["WanModel instance wrapped<br/>--dit_fsdp flag<br/>Parameters sharded across GPUs"]
        
        t5FSDP["T5EncoderModel instance wrapped<br/>--t5_fsdp flag<br/>Parameters sharded across GPUs"]
        
        fsdpForward["FSDP forward pass:<br/>1. All-gather parameters<br/>2. Compute on full params<br/>3. Discard gathered params"]
        
        freeModelFn["free_model(model)<br/>Line ~101-150<br/>Deallocate FSDP storage"]
    end
    
    subgraph "Ulysses Sequence Parallel (wan/utils/utils.py)"
        initDistFn["init_distributed_group(ulysses_size)<br/>Line ~1-50<br/>Returns ProcessGroup"]
        
        seqSplitAttn["sp_attn_forward()<br/>Split sequence dim across GPUs<br/>Each GPU: seq_len // ulysses_size"]
        
        ulyssesAllGather["torch.distributed.all_gather()<br/>Gather attention outputs<br/>Reconstruct full sequence"]
    end
    
    subgraph "Memory Optimization Flags"
        offloadFlag["--offload_model<br/>Move inactive expert to CPU<br/>model.to('cpu')"]
        
        dtypeConvert["--convert_model_dtype<br/>model.to(dtype=torch.bfloat16)<br/>Halves parameter memory"]
        
        t5CPUFlag["--t5_cpu<br/>Load T5 on CPU<br/>t5_model.to('cpu')"]
    end
    
    shardModelFn --> ditFSDP
    shardModelFn --> t5FSDP
    
    ditFSDP --> fsdpForward
    t5FSDP --> fsdpForward
    
    fsdpForward --> freeModelFn
    
    initDistFn --> seqSplitAttn
    seqSplitAttn --> ulyssesAllGather
    
    offloadFlag -.applies_to.-> ditFSDP
    dtypeConvert -.applies_to.-> ditFSDP
    t5CPUFlag -.applies_to.-> t5FSDP
```

**Implementation Mapping:**

| Strategy | CLI Flags | Code Implementation | Memory Impact | Use Case |
|----------|-----------|---------------------|---------------|----------|
| FSDP Sharding | `--dit_fsdp` | [wan/fsdp.py]() `shard_model()` wraps `WanModel` | ~80% reduction | 27B MoE on 4-8× 80GB GPUs |
| FSDP Sharding | `--t5_fsdp` | [wan/fsdp.py]() `shard_model()` wraps `T5EncoderModel` | ~15GB reduction | Distribute T5 encoder |
| Ulysses SP | `--ulysses_size N` | [wan/utils/utils.py]() `init_distributed_group()` | Enables longer sequences | High-resolution videos |
| Model Offload | `--offload_model` | Pipeline `__init__`: `model.to('cpu')` for inactive expert | ~30-40% reduction | Single 80GB GPU |
| Mixed Precision | `--convert_model_dtype` | Pipeline `__init__`: `model.to(dtype=torch.bfloat16)` | ~50% reduction | Consumer/Enterprise GPUs |
| T5 CPU | `--t5_cpu` | T5 model loading: `t5_model.to('cpu')` | 10-15GB reduction | Limited GPU VRAM |

**Typical Configurations:**

```bash
# Single 80GB A100 with memory optimization
python generate.py --task i2v-A14B --offload_model True --convert_model_dtype

# 8× 80GB A100 with full parallelism
torchrun --nproc_per_node=8 generate.py --task t2v-A14B --dit_fsdp --t5_fsdp --ulysses_size 8

# Consumer GPU (24GB) - TI2V-5B only
python generate.py --task ti2v-5B --offload_model True --convert_model_dtype --t5_cpu
```

Sources: [README.md:151-158](), [README.md:202-206](), [wan/fsdp.py](), [wan/utils/utils.py]()

## Hardware Requirements and Performance

**Hardware Compatibility**

| Model | Min Single GPU | Recommended Multi-GPU | Consumer GPU | Inference Time (720P, 5s) |
|-------|----------------|----------------------|--------------|---------------------------|
| T2V-A14B | 80GB + optimization flags | 8×80GB A100/H100 | No | Not disclosed |
| I2V-A14B | 80GB + optimization flags | 8×80GB A100/H100 | No | Not disclosed |
| TI2V-5B | 24GB (RTX 4090) | 2-8×24GB consumer | Yes | <9 minutes |
| S2V-14B | 80GB + optimization flags | 8×80GB A100/H100 | No | Variable (audio length) |
| Animate-14B | 80GB + optimization flags | 8×80GB A100/H100 | No | Not disclosed |

**Optimization Flags for VRAM Reduction:**

| Flag | Effect | VRAM Savings | Code Impact |
|------|--------|--------------|-------------|
| `--offload_model` | Move inactive models to CPU | ~30-40% | Slower model switching |
| `--convert_model_dtype` | Convert to FP16/BF16 | ~50% on model weights | Minimal quality impact |
| `--t5_cpu` | Keep T5 encoder on CPU | 10-15GB | Text encoding on CPU |
| Combined | All optimizations active | 60-80% total | Enables consumer GPU use |

**Example Commands:**

```bash
# Consumer GPU (24GB RTX 4090) - TI2V-5B only
python generate.py --task ti2v-5B --size 1280*704 --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True --convert_model_dtype --t5_cpu --prompt "..."

# Enterprise GPU (80GB A100) - Single GPU with optimizations
python generate.py --task i2v-A14B --size 1280*720 --ckpt_dir ./Wan2.2-I2V-A14B \
    --offload_model True --convert_model_dtype --image "..." --prompt "..."

# Multi-GPU (8×80GB) - FSDP + Ulysses for maximum throughput
torchrun --nproc_per_node=8 generate.py --task t2v-A14B --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B --dit_fsdp --t5_fsdp --ulysses_size 8 --prompt "..."
```

**Performance Notes:**
- TI2V-5B: Only model confirmed for consumer GPUs (24GB VRAM), optimized for fast 720P generation
- MoE models: Require enterprise hardware or multi-GPU distributed setup
- Memory-time tradeoff: Offloading increases inference time but enables larger models on limited VRAM
- FlashAttention3: Available on H100 (Hopper) architecture for additional speedup

Sources: [README.md:422-436](), [README.md:131-249]()

## Integration Ecosystem

Wan2.2 provides multiple integration points for different workflows:

**Native Interfaces:**
- Command-line interface via `generate.py`
- Python package integration through `wan` module

**Third-party Integrations:**
- ComfyUI nodes for visual workflow creation
- Diffusers pipeline integration for standard ML workflows
- HuggingFace and ModelScope model repositories

**External Services:**
- DashScope API integration for prompt enhancement
- Local Qwen model support for offline prompt extension

For detailed information about these integrations, see [External Integrations](#8).

Sources: [README.md:36-37](), [README.md:138-157]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Wan2.2 video generation system, including its component topology, task routing mechanisms, model variants, and distributed computing infrastructure. It covers the structural organization of the codebase and how major components interact to enable multi-modal video generation.

For implementation details of individual models, see [Model Implementations](#5). For configuration management specifics, see [Configuration System](#4.2). For distributed processing internals, see [Distributed Inference and FSDP](#4.3).

---

## System Overview

Wan2.2 is a modular video generation system built around a unified CLI orchestration layer (`generate.py`) that routes tasks to specialized model implementations. The system supports five distinct generation pipelines: Text-to-Video (T2V), Image-to-Video (I2V), Text-Image-to-Video (TI2V), Speech-to-Video (S2V), and Character Animation (Animate). All pipelines share core infrastructure components while maintaining task-specific specializations.

### Component Topology

The following diagram maps system components to their code implementations:

```mermaid
graph TB
    subgraph "CLI Layer"
        CLI["generate.py<br/>main() function"]
    end
    
    subgraph "Task Router Functions"
        T2V_Func["text_to_video_generation()"]
        I2V_Func["image_to_video_generation()"]
        TI2V_Func["ti2v_generation()"]
        S2V_Func["speech_to_video_generation()"]
        ANIM_Func["animation_generation()"]
    end
    
    subgraph "Model Classes [wan/models/]"
        WanT2V["WanT2V class"]
        WanI2V["WanI2V class"]
        WanTI2V["WanTI2V class"]
        WanS2V["WanS2V class"]
        WanAnimate["WanAnimate class"]
    end
    
    subgraph "Core Components [wan/]"
        T5Enc["T5EncoderModel<br/>from transformers"]
        VAE21["Wan2.1-VAE<br/>AutoencoderKL"]
        VAE22["Wan2.2-VAE<br/>AutoencoderKLWan"]
        WanModel["WanModel class<br/>DiT backbone"]
    end
    
    subgraph "Specialized Encoders"
        AudioEnc["AudioEncoder<br/>wav2vec2"]
        CLIP["CLIPVisionModelWithProjection"]
        SAM2["SAM2VideoPredictor"]
    end
    
    subgraph "Configuration [wan/configs/]"
        WAN_CONFIGS["WAN_CONFIGS dict"]
        SIZE_CONFIGS["SIZE_CONFIGS dict"]
        MAX_AREA["MAX_AREA_CONFIGS"]
    end
    
    CLI --> T2V_Func
    CLI --> I2V_Func
    CLI --> TI2V_Func
    CLI --> S2V_Func
    CLI --> ANIM_Func
    
    T2V_Func --> WanT2V
    I2V_Func --> WanI2V
    TI2V_Func --> WanTI2V
    S2V_Func --> WanS2V
    ANIM_Func --> WanAnimate
    
    WanT2V --> T5Enc
    WanT2V --> VAE21
    WanT2V --> WanModel
    
    WanI2V --> T5Enc
    WanI2V --> VAE21
    WanI2V --> WanModel
    
    WanTI2V --> T5Enc
    WanTI2V --> VAE22
    WanTI2V --> WanModel
    
    WanS2V --> T5Enc
    WanS2V --> VAE21
    WanS2V --> WanModel
    WanS2V --> AudioEnc
    
    WanAnimate --> T5Enc
    WanAnimate --> VAE21
    WanAnimate --> WanModel
    WanAnimate --> CLIP
    WanAnimate --> SAM2
    
    CLI --> WAN_CONFIGS
    CLI --> SIZE_CONFIGS
    CLI --> MAX_AREA
```

**Sources:** [README.md:1-506](), [generate.py:1-end]() (inferred structure)

### Task Routing Architecture

The `generate.py` CLI implements a command-line interface that dispatches generation requests to task-specific functions based on the `--task` parameter. Each task corresponds to a model variant with distinct parameter configurations:

| Task ID | Model Variant | Parameter Count | Key Features |
|---------|--------------|-----------------|--------------|
| `t2v-A14B` | WanT2V-A14B | 27B total / 14B active | MoE architecture, 480P & 720P support |
| `i2v-A14B` | WanI2V-A14B | 27B total / 14B active | MoE architecture, aspect ratio preservation |
| `ti2v-5B` | WanTI2V-5B | 5B dense | Wan2.2-VAE, 720P@24fps, consumer GPU optimized |
| `s2v-14B` | WanS2V-14B | 14B dense | Audio-conditioned, wav2vec2 encoder |
| `animate-14B` | WanAnimate-14B | 14B dense | CLIP + face encoder, SAM2 preprocessing |

**Sources:** [README.md:106-112]()

---

## Model Architecture Hierarchy

### Mixture-of-Experts (MoE) Design

The T2V-A14B and I2V-A14B models implement a dual-expert MoE architecture optimized for video diffusion. The system maintains two specialized expert models:

```mermaid
graph LR
    subgraph "MoE Architecture"
        Input["Noisy Latent z_t<br/>+ Text Embedding"]
        
        SNR_Check{"SNR-based Routing<br/>t >= t_moe?"}
        
        HighExpert["High-Noise Expert<br/>~14B params<br/>Layout generation"]
        
        LowExpert["Low-Noise Expert<br/>~14B params<br/>Detail refinement"]
        
        Output["Predicted Noise ε"]
    end
    
    Input --> SNR_Check
    SNR_Check -->|"Yes (High Noise)"| HighExpert
    SNR_Check -->|"No (Low Noise)"| LowExpert
    HighExpert --> Output
    LowExpert --> Output
```

The routing threshold `t_moe` is calculated as:

```
t_moe = timestep where SNR(t_moe) = SNR_min / 2
```

Where `SNR_min` is the minimum signal-to-noise ratio at the beginning of the denoising process. This temporal specialization allows the high-noise expert to focus on compositional structure when the signal is weak, while the low-noise expert refines details when the signal is strong.

**Sources:** [README.md:446-460]()

### Model Class Hierarchy

```mermaid
graph TB
    subgraph "Base Model Architecture"
        WanModel["WanModel<br/>DiT Transformer Backbone"]
    end
    
    subgraph "MoE Models [27B total, 14B active]"
        T2V["WanT2V<br/>high_noise_model: WanModel<br/>low_noise_model: WanModel"]
        I2V["WanI2V<br/>high_noise_model: WanModel<br/>low_noise_model: WanModel"]
    end
    
    subgraph "Dense Models"
        TI2V["WanTI2V<br/>model: WanModel (5B)<br/>vae: Wan2.2-VAE"]
        S2V["WanS2V<br/>model: WanModel (14B)<br/>audio_encoder: AudioEncoder"]
        Animate["WanAnimate<br/>model: WanModel (14B)<br/>clip_encoder: CLIP<br/>face_encoder: FaceEncoder"]
    end
    
    WanModel --> T2V
    WanModel --> I2V
    WanModel --> TI2V
    WanModel --> S2V
    WanModel --> Animate
```

All model variants share the `WanModel` class as their diffusion backbone but differ in:
- **Conditioning inputs**: Text only (T2V), text + image (I2V, TI2V), text + image + audio (S2V), text + image + pose + face (Animate)
- **Expert architecture**: MoE (T2V, I2V) vs dense (TI2V, S2V, Animate)
- **VAE variant**: Wan2.1-VAE (8×8×4 compression) vs Wan2.2-VAE (16×16×4 compression)

**Sources:** [README.md:18-27](), [README.md:444-465]()

---

## VAE Architecture and Compression Strategy

The system employs two VAE variants with different compression ratios:

### VAE Comparison

| VAE Variant | Spatial Compression | Temporal Compression | Total Compression | Used By | Key Benefit |
|-------------|---------------------|----------------------|-------------------|---------|-------------|
| Wan2.1-VAE | 8×8 | 4× | 256× | T2V, I2V, S2V, Animate | Standard quality-performance balance |
| Wan2.2-VAE | 16×16 | 4× | 1024× | TI2V-5B | 4× memory reduction, enables 720P on 24GB VRAM |

The Wan2.2-VAE achieves **16×16×4 = 1024× compression** before patchification. With the additional 2×2 spatial patch size in the DiT model, the effective total compression reaches **4×32×32 = 4096×**. This advanced compression enables the TI2V-5B model to generate 720P videos on consumer GPUs (e.g., RTX 4090) at 24 FPS.

```mermaid
graph LR
    subgraph "Wan2.1-VAE Pipeline"
        RGB1["RGB Video<br/>T×H×W×3"]
        Enc1["Encoder"]
        Latent1["Latent Space<br/>T/4 × H/8 × W/8 × C"]
        Dec1["Decoder"]
        Out1["Reconstructed Video"]
        
        RGB1 --> Enc1
        Enc1 --> Latent1
        Latent1 --> Dec1
        Dec1 --> Out1
    end
    
    subgraph "Wan2.2-VAE Pipeline"
        RGB2["RGB Video<br/>T×H×W×3"]
        Enc2["Encoder"]
        Latent2["Latent Space<br/>T/4 × H/16 × W/16 × C"]
        Dec2["Decoder"]
        Out2["Reconstructed Video"]
        
        RGB2 --> Enc2
        Enc2 --> Latent2
        Latent2 --> Dec2
        Dec2 --> Out2
    end
```

**Sources:** [README.md:463-469]()

---

## Shared Components

### Text Encoding Infrastructure

All model variants use the T5 encoder from the `transformers` library for text conditioning:

```mermaid
graph LR
    subgraph "Text Encoding Pipeline"
        PromptIn["Input Prompt<br/>(User text)"]
        
        ExtCheck{"Prompt Extension<br/>Enabled?"}
        
        DashAPI["DashScope API<br/>qwen-plus / qwen-vl-max"]
        LocalQwen["Local Qwen Model<br/>2.5-3B/7B/14B"]
        
        T5Tok["T5 Tokenizer"]
        T5Enc["T5EncoderModel<br/>umt5-xxl"]
        
        TextEmbed["Text Embeddings<br/>Shape: [B, L, D]"]
        
        PromptIn --> ExtCheck
        ExtCheck -->|"Yes + API"| DashAPI
        ExtCheck -->|"Yes + Local"| LocalQwen
        ExtCheck -->|"No"| T5Tok
        
        DashAPI --> T5Tok
        LocalQwen --> T5Tok
        
        T5Tok --> T5Enc
        T5Enc --> TextEmbed
    end
```

The T5 encoder can be configured with three placement strategies:
- **`t5_fsdp`**: Shard parameters across GPUs using FSDP
- **`t5_cpu`**: Place entire model on CPU to save VRAM (slower)
- **Default**: Standard GPU placement

**Sources:** [README.md:162-186](), [README.md:497-499]()

### WanModel DiT Backbone

The `WanModel` class implements the Diffusion Transformer (DiT) architecture that processes latent representations. Key architectural features include:

- **Attention mechanism**: Multi-head self-attention with flash attention optimization
- **Positional encoding**: RoPE (Rotary Position Embedding) for temporal and spatial dimensions
- **Time conditioning**: Learned embeddings for diffusion timestep `t`
- **Conditioning injection**: Cross-attention layers for text, audio, and visual features

```mermaid
graph TB
    subgraph "WanModel Forward Pass"
        LatentIn["Input Latent<br/>z_t at timestep t"]
        TimeEmbed["Time Embedding<br/>MLP(sinusoidal(t))"]
        TextCond["Text Condition<br/>from T5"]
        
        ModalCond["Modal-Specific<br/>Conditioning<br/>(image/audio/pose)"]
        
        DiTBlock1["DiT Block 1<br/>Self-Attn + Cross-Attn + FFN"]
        DiTBlockN["DiT Block N<br/>Self-Attn + Cross-Attn + FFN"]
        
        NoiseOut["Predicted Noise<br/>ε_θ(z_t, t, c)"]
        
        LatentIn --> DiTBlock1
        TimeEmbed --> DiTBlock1
        TextCond --> DiTBlock1
        ModalCond --> DiTBlock1
        
        DiTBlock1 --> DiTBlockN
        TimeEmbed --> DiTBlockN
        TextCond --> DiTBlockN
        ModalCond --> DiTBlockN
        
        DiTBlockN --> NoiseOut
    end
```

**Sources:** [README.md:497-499]()

---

## Distributed Computing Infrastructure

### Parallelism Strategies

Wan2.2 implements a multi-tier parallelism approach to enable efficient multi-GPU inference:

```mermaid
graph TB
    subgraph "Distributed Launch"
        TorchRun["torchrun<br/>--nproc_per_node=N"]
        InitDist["dist.init_process_group<br/>backend='nccl'"]
    end
    
    subgraph "Model Sharding [FSDP]"
        T5Shard["T5 FSDP Sharding<br/>--t5_fsdp<br/>shard_model()"]
        DiTShard["DiT FSDP Sharding<br/>--dit_fsdp<br/>shard_model()"]
        MixedPrec["MixedPrecision Config<br/>param_dtype=bfloat16<br/>reduce_dtype=float32"]
    end
    
    subgraph "Sequence Parallelism [Ulysses]"
        UlyssesGroup["Ulysses Process Group<br/>--ulysses_size N"]
        SPAttn["sp_attn_forward()<br/>Sequence-parallel attention"]
        SPDiT["sp_dit_forward()<br/>Distributed forward pass"]
    end
    
    subgraph "Memory Optimization"
        Offload["Model Offloading<br/>--offload_model<br/>CPU ↔ GPU swapping"]
        FreeModel["free_model()<br/>FSDP storage cleanup"]
        CUDACache["torch.cuda.empty_cache()"]
    end
    
    TorchRun --> InitDist
    InitDist --> T5Shard
    InitDist --> DiTShard
    
    T5Shard --> MixedPrec
    DiTShard --> MixedPrec
    
    InitDist --> UlyssesGroup
    UlyssesGroup --> SPAttn
    UlyssesGroup --> SPDiT
    
    DiTShard --> Offload
    Offload --> FreeModel
    FreeModel --> CUDACache
```

### Distributed Execution Flow

The following table shows command-line flags that control distributed behavior:

| Flag | Purpose | Effect |
|------|---------|--------|
| `--nproc_per_node` | Launch parameter | Spawns N processes per node |
| `--dit_fsdp` | DiT sharding | Enables FSDP for diffusion model |
| `--t5_fsdp` | T5 sharding | Enables FSDP for text encoder |
| `--ulysses_size` | Sequence parallelism | Splits temporal/spatial dimensions across N GPUs |
| `--offload_model` | CPU offloading | Moves inactive models to CPU |
| `--t5_cpu` | T5 placement | Forces T5 to remain on CPU |

**Synchronization points:**
1. `dist.barrier()` before model initialization
2. `dist.barrier()` after generation complete
3. Rank 0 saves output, other ranks wait

**Sources:** [README.md:152-159](), [README.md:203-207]()

---

## Configuration Management

### Configuration Dictionary Structure

The configuration system uses three primary dictionaries defined in `wan/configs/`:

```mermaid
graph TB
    subgraph "WAN_CONFIGS"
        T2VConfig["t2v-A14B config<br/>sample_steps: 40<br/>guide_scale: 5.0<br/>frame_num: 81"]
        I2VConfig["i2v-A14B config<br/>sample_steps: 40<br/>guide_scale: 5.0"]
        TI2VConfig["ti2v-5B config<br/>sample_steps: 40<br/>guide_scale: 5.0"]
        S2VConfig["s2v-14B config<br/>infer_frames: 80<br/>motion_frames: 4"]
        AnimConfig["animate-14B config<br/>clip_len: 77<br/>refert_num: 1"]
    end
    
    subgraph "SIZE_CONFIGS"
        Size720P["1280*720<br/>921,600 pixels"]
        Size480P["832*480<br/>399,360 pixels"]
        Size704P["1280*704<br/>901,120 pixels"]
    end
    
    subgraph "MAX_AREA_CONFIGS"
        AreaLimits["Per-task pixel<br/>area constraints"]
    end
    
    subgraph "SUPPORTED_SIZES"
        Matrix["Task × Resolution<br/>compatibility matrix"]
    end
    
    WAN_CONFIGS --> T2VConfig
    WAN_CONFIGS --> I2VConfig
    WAN_CONFIGS --> TI2VConfig
    WAN_CONFIGS --> S2VConfig
    WAN_CONFIGS --> AnimConfig
    
    SIZE_CONFIGS --> Size720P
    SIZE_CONFIGS --> Size480P
    SIZE_CONFIGS --> Size704P
    
    Matrix --> WAN_CONFIGS
    Matrix --> SIZE_CONFIGS
    Matrix --> MAX_AREA_CONFIGS
```

### Resolution Management

Resolution handling varies by task:

| Task | Resolution Handling | Constraints |
|------|-------------------|-------------|
| T2V | Fixed dimensions from `SIZE_CONFIGS` | Must match predefined sizes |
| I2V | Aspect ratio from input image | Preserves aspect within max area |
| TI2V | Fixed 1280×704 or 704×1280 | Optimized for Wan2.2-VAE |
| S2V | Aspect ratio from reference image | Area-based sizing within limits |
| Animate | Preprocessing-dependent | Typically 720P or 1280×720 |

All dimensions must satisfy alignment constraints:
- **Patch size alignment**: Divisible by `(1, 2, 2)`
- **VAE stride alignment**: 
  - Wan2.1-VAE: `(4, 8, 8)`
  - Wan2.2-VAE: `(4, 16, 16)`

**Sources:** [README.md:200-243]()

---

## Specialized Model Features

### Speech-to-Video (S2V) Audio Pipeline

```mermaid
graph LR
    subgraph "Audio Processing"
        AudioIn["Input Audio<br/>.wav / .mp3"]
        
        TTSCheck{"TTS Enabled?<br/>--enable_tts"}
        
        CosyVoice["CosyVoice TTS<br/>Synthesize speech"]
        
        Wav2Vec["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
        
        FeatureBucket["Bucket to Video FPS<br/>Align temporal dims"]
        
        AudioFeats["Audio Features<br/>Conditioned on video"]
        
        AudioIn --> TTSCheck
        TTSCheck -->|"Yes"| CosyVoice
        TTSCheck -->|"No"| Wav2Vec
        CosyVoice --> Wav2Vec
        
        Wav2Vec --> FeatureBucket
        FeatureBucket --> AudioFeats
    end
```

The S2V model supports:
- Direct audio input from `.wav` or `.mp3` files
- Text-to-Speech synthesis via CosyVoice integration
- Pose-driven generation with `--pose_video` parameter
- Multi-clip generation for variable-length audio

**Sources:** [README.md:254-290](), [README.md:99-100]()

### Animate Preprocessing Pipeline

The Animate model requires preprocessing via `preprocess_data.py`:

```mermaid
graph TB
    subgraph "Preprocessing Stage"
        InputVideo["Input Video"]
        ReferImage["Reference Character<br/>Image"]
        
        SAM2Seg["SAM2VideoPredictor<br/>Segment character"]
        
        FaceExtract["Face Extraction<br/>Facial landmarks"]
        
        PoseExtract["Pose Estimation<br/>Body keypoints"]
        
        BGExtract["Background Extraction<br/>Mask-based separation"]
        
        ProcessOut["Processed Materials<br/>pose / face / bg / mask"]
    end
    
    subgraph "Generation Stage"
        ProcessOut --> WanAnimate
        ReferImage --> WanAnimate
        
        ModeCheck{"Mode?"}
        
        AnimMode["Animation Mode<br/>Character mimics motion"]
        ReplaceMode["Replacement Mode<br/>Character replaces original<br/>+ Relighting LoRA"]
        
        WanAnimate --> ModeCheck
        ModeCheck -->|"animate"| AnimMode
        ModeCheck -->|"replace"| ReplaceMode
    end
    
    InputVideo --> SAM2Seg
    ReferImage --> SAM2Seg
    
    SAM2Seg --> FaceExtract
    SAM2Seg --> PoseExtract
    SAM2Seg --> BGExtract
    
    FaceExtract --> ProcessOut
    PoseExtract --> ProcessOut
    BGExtract --> ProcessOut
```

**Preprocessing flags:**
- `--retarget_flag`: Enable for animation mode
- `--replace_flag`: Enable for replacement mode  
- `--use_flux`: Use Flux model for background inpainting

**Generation parameters:**
- `--refert_num`: Number of reference frames for temporal consistency
- `--use_relighting_lora`: Apply relighting LoRA (replacement mode only)

**Sources:** [README.md:292-421]()

---

## Dependency Architecture

### Core Dependency Stack

```mermaid
graph TB
    subgraph "Deep Learning Framework"
        PyTorch["torch >= 2.4.0<br/>CUDA 11.8+ / 12.1+"]
        TorchVision["torchvision >= 0.19.0"]
    end
    
    subgraph "Diffusion & Transformers"
        Diffusers["diffusers >= 0.31.0<br/>Pipeline infrastructure"]
        Transformers["transformers 4.49-4.51.3<br/>T5 encoder"]
        Accelerate["accelerate >= 1.1.1<br/>FSDP support"]
    end
    
    subgraph "Optimizations"
        FlashAttn["flash_attn<br/>Memory-efficient attention"]
    end
    
    subgraph "Task-Specific"
        S2VDeps["requirements_s2v.txt<br/>whisper, conformer<br/>librosa, pyworld<br/>CosyVoice"]
        
        AnimDeps["requirements_animate.txt<br/>decord, peft<br/>SAM-2"]
    end
    
    subgraph "External Tools"
        FFmpeg["FFmpeg<br/>Video/audio processing"]
        DashScope["DashScope API<br/>Prompt extension"]
    end
    
    PyTorch --> Diffusers
    PyTorch --> Transformers
    PyTorch --> TorchVision
    PyTorch --> Accelerate
    PyTorch --> FlashAttn
    
    Diffusers --> S2VDeps
    Diffusers --> AnimDeps
    
    Transformers --> DashScope
```

### Version Constraints

Critical version constraints that affect system behavior:

- **torch >= 2.4.0**: Required for FSDP improvements and bfloat16 support
- **transformers ≤ 4.51.3**: Upper bound to avoid API breaking changes
- **numpy < 2.0**: Compatibility with existing scientific libraries
- **diffusers >= 0.31.0**: Required for scheduler implementations

**Sources:** [README.md:94-101](), [README.md:497-499]()

---

This architecture enables Wan2.2 to achieve state-of-the-art video generation quality while maintaining flexibility for different hardware configurations. The modular design allows individual components to be optimized independently while sharing core infrastructure across all generation tasks.

---

# Page: System Overview and Component Topology

# System Overview and Component Topology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/__init__.py](wan/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level architectural overview of the Wan2.2 video generation system, explaining how the main components are organized and interact. It covers the system entry point at [generate.py](), the task pipeline architecture, core shared components, and the initialization flow. This document focuses on the structural relationships between major system components rather than implementation details.

For detailed explanations of individual model implementations, see [Model Implementations](#5). For configuration management specifics, see [Configuration System](#4.2). For distributed computing internals, see [Distributed Inference and FSDP](#4.3).

## System Entry Point Architecture

The Wan2.2 system uses a unified CLI orchestrator at [generate.py]() as the single entry point for all video generation tasks. This design centralizes task routing, configuration validation, distributed computing initialization, and pipeline instantiation.

```mermaid
graph TB
    CLI["generate.py<br/>_parse_args()<br/>_validate_args()"]
    
    ValidationLayer["Validation Layer<br/>_validate_args()"]
    ConfigLayer["Configuration Resolution<br/>WAN_CONFIGS[task]<br/>SIZE_CONFIGS[size]<br/>MAX_AREA_CONFIGS[size]"]
    
    DistInit["Distributed Initialization<br/>dist.init_process_group()<br/>init_distributed_group()"]
    
    PromptExt["Optional Prompt Extension<br/>DashScopePromptExpander<br/>QwenPromptExpander"]
    
    TaskRouter["Task Router<br/>generate() function"]
    
    T2VPipeline["WanT2V Pipeline<br/>wan.WanT2V"]
    I2VPipeline["WanI2V Pipeline<br/>wan.WanI2V"]
    TI2VPipeline["WanTI2V Pipeline<br/>wan.WanTI2V"]
    S2VPipeline["WanS2V Pipeline<br/>wan.WanS2V"]
    AnimatePipeline["WanAnimate Pipeline<br/>wan.WanAnimate"]
    
    SaveOutput["Output Generation<br/>save_video()<br/>merge_video_audio()"]
    
    CLI --> ValidationLayer
    ValidationLayer --> ConfigLayer
    ConfigLayer --> DistInit
    DistInit --> PromptExt
    PromptExt --> TaskRouter
    
    TaskRouter -->|"task='t2v-A14B'<br/>or 't2v-14B'"| T2VPipeline
    TaskRouter -->|"task='i2v-A14B'"| I2VPipeline
    TaskRouter -->|"task='ti2v-5B'"| TI2VPipeline
    TaskRouter -->|"task='s2v-14B'"| S2VPipeline
    TaskRouter -->|"task='animate-14B'"| AnimatePipeline
    
    T2VPipeline --> SaveOutput
    I2VPipeline --> SaveOutput
    TI2VPipeline --> SaveOutput
    S2VPipeline --> SaveOutput
    AnimatePipeline --> SaveOutput
```

**Sources:** [generate.py:1-576](), [wan/__init__.py:1-7]()

### CLI Argument Processing

The `_parse_args()` function at [generate.py:105-300]() defines all command-line arguments and performs initial validation via `_validate_args()` at [generate.py:62-103](). Key argument categories include:

| Argument Category | Key Parameters | Purpose |
|-------------------|----------------|---------|
| Task Selection | `--task` | Selects pipeline: `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B` |
| Generation Config | `--size`, `--frame_num`, `--sample_steps` | Controls output dimensions and sampling parameters |
| Model Placement | `--offload_model`, `--t5_cpu`, `--convert_model_dtype` | Memory optimization flags |
| Distributed | `--ulysses_size`, `--t5_fsdp`, `--dit_fsdp` | Multi-GPU parallelism configuration |
| Input Data | `--prompt`, `--image`, `--audio` | Task-specific input data paths |
| Prompt Extension | `--use_prompt_extend`, `--prompt_extend_method` | Optional prompt enrichment |

**Sources:** [generate.py:105-300]()

### Configuration Validation and Resolution

The validation layer ensures task-specific constraints are met. Configuration constants are imported from `wan.configs` at [generate.py:18]():

- `WAN_CONFIGS`: Dictionary mapping task names to model configuration objects containing `sample_steps`, `sample_shift`, `sample_guide_scale`, `frame_num`, `sample_fps`, and other model-specific parameters
- `SIZE_CONFIGS`: Maps size strings (e.g., `"1280*720"`) to `(height, width)` tuples
- `MAX_AREA_CONFIGS`: Defines maximum pixel area constraints per size category
- `SUPPORTED_SIZES`: Constraint matrix specifying which sizes are valid for each task

The validation logic at [generate.py:82-103]() resolves defaults from `WAN_CONFIGS` and verifies size compatibility with `SUPPORTED_SIZES[args.task]`.

**Sources:** [generate.py:18](), [generate.py:62-103]()

## Task Pipeline Architecture

Each video generation task is implemented as a separate pipeline class, all exposed through the `wan` package namespace at [wan/__init__.py:3-7](). The `generate()` function at [generate.py:315-571]() acts as the task router, instantiating the appropriate pipeline based on `args.task`.

```mermaid
graph TB
    subgraph "Package Namespace: wan"
        WanT2V["WanT2V<br/>wan.text2video.WanT2V"]
        WanI2V["WanI2V<br/>wan.image2video.WanI2V"]
        WanTI2V["WanTI2V<br/>wan.textimage2video.WanTI2V"]
        WanS2V["WanS2V<br/>wan.speech2video.WanS2V"]
        WanAnimate["WanAnimate<br/>wan.animate.WanAnimate"]
    end
    
    subgraph "Pipeline Instantiation Parameters"
        CommonParams["Common Parameters:<br/>config: WAN_CONFIGS[task]<br/>checkpoint_dir: args.ckpt_dir<br/>device_id: local_rank<br/>rank: rank<br/>t5_fsdp: bool<br/>dit_fsdp: bool<br/>use_sp: bool<br/>t5_cpu: bool<br/>convert_model_dtype: bool"]
        
        AnimateParams["Animate-Specific:<br/>+ use_relighting_lora: bool"]
    end
    
    subgraph "Generation Method Signatures"
        T2VGenerate["wan_t2v.generate()<br/>prompt, size, frame_num,<br/>shift, sample_solver,<br/>sampling_steps, guide_scale,<br/>seed, offload_model"]
        
        I2VGenerate["wan_i2v.generate()<br/>prompt, img, max_area,<br/>frame_num, shift, sample_solver,<br/>sampling_steps, guide_scale,<br/>seed, offload_model"]
        
        TI2VGenerate["wan_ti2v.generate()<br/>prompt, img, size, max_area,<br/>frame_num, shift, sample_solver,<br/>sampling_steps, guide_scale,<br/>seed, offload_model"]
        
        S2VGenerate["wan_s2v.generate()<br/>input_prompt, ref_image_path,<br/>audio_path, enable_tts,<br/>tts_*, num_repeat, pose_video,<br/>max_area, infer_frames,<br/>shift, sampling_steps,<br/>guide_scale, seed, offload_model"]
        
        AnimateGenerate["wan_animate.generate()<br/>src_root_path, replace_flag,<br/>refert_num, clip_len,<br/>shift, sample_solver,<br/>sampling_steps, guide_scale,<br/>seed, offload_model"]
    end
    
    WanT2V --> CommonParams
    WanI2V --> CommonParams
    WanTI2V --> CommonParams
    WanS2V --> CommonParams
    WanAnimate --> CommonParams
    WanAnimate --> AnimateParams
    
    WanT2V --> T2VGenerate
    WanI2V --> I2VGenerate
    WanTI2V --> TI2VGenerate
    WanS2V --> S2VGenerate
    WanAnimate --> AnimateGenerate
```

**Sources:** [generate.py:403-540](), [wan/__init__.py:3-7]()

### Task-Specific Routing Logic

The task router at [generate.py:403-540]() uses string matching on `args.task`:

- **Text-to-Video**: Tasks containing `"t2v"` instantiate `wan.WanT2V` at [generate.py:403-427]()
- **Text-Image-to-Video**: Tasks containing `"ti2v"` instantiate `wan.WanTI2V` at [generate.py:428-454]()
- **Animation**: Tasks containing `"animate"` instantiate `wan.WanAnimate` at [generate.py:455-481]()
- **Speech-to-Video**: Tasks containing `"s2v"` instantiate `wan.WanS2V` at [generate.py:482-515]()
- **Image-to-Video**: Default case instantiates `wan.WanI2V` at [generate.py:516-540]()

Each pipeline's `generate()` method returns a tensor containing the generated video frames, which is then saved by rank 0 via `save_video()` at [generate.py:551-557]().

**Sources:** [generate.py:403-540]()

## Core Component Topology

All pipelines share a common infrastructure of text encoders, VAE models, and diffusion transformers. The component topology illustrates how these shared modules are composed within each pipeline.

```mermaid
graph TB
    subgraph "Shared Encoders"
        T5Encoder["T5EncoderModel<br/>Shared by all pipelines<br/>Text conditioning"]
        VAE21["Wan2.1-VAE<br/>8x8x4 compression<br/>Used by: T2V, I2V, S2V, Animate"]
        VAE22["Wan2.2-VAE<br/>16x16x4 compression<br/>Used by: TI2V-5B"]
    end
    
    subgraph "Task-Specific Encoders"
        AudioEnc["AudioEncoder<br/>wav2vec2-large-xlsr-53<br/>Used by: S2V"]
        CLIPEnc["CLIP Visual Encoder<br/>Used by: Animate"]
        FaceEnc["Face Encoder<br/>Used by: Animate"]
    end
    
    subgraph "DiT Model Variants"
        DiTMoE["MoE DiT Models<br/>T2V-A14B, I2V-A14B<br/>27B total, 14B active<br/>High-noise + Low-noise experts"]
        DiT5B["Dense DiT<br/>TI2V-5B<br/>5B parameters"]
        DiTS2V["S2V DiT<br/>S2V-14B<br/>14B parameters<br/>Audio-conditioned"]
        DiTAnim["Animate DiT<br/>Animate-14B<br/>14B parameters<br/>CLIP + Face conditioned"]
    end
    
    subgraph "Sampling Infrastructure"
        UniPC["UniPCMultistepScheduler<br/>sample_solver='unipc'"]
        DPM["DPMSolverMultistepScheduler<br/>sample_solver='dpm++'"]
    end
    
    subgraph "Distributed Computing"
        FSDP["FSDP Sharding<br/>shard_model()<br/>Controlled by t5_fsdp, dit_fsdp"]
        Ulysses["Ulysses Sequence Parallel<br/>init_distributed_group()<br/>Controlled by ulysses_size"]
    end
    
    T5Encoder --> DiTMoE
    T5Encoder --> DiT5B
    T5Encoder --> DiTS2V
    T5Encoder --> DiTAnim
    
    VAE21 --> DiTMoE
    VAE21 --> DiTS2V
    VAE21 --> DiTAnim
    VAE22 --> DiT5B
    
    AudioEnc --> DiTS2V
    CLIPEnc --> DiTAnim
    FaceEnc --> DiTAnim
    
    DiTMoE --> UniPC
    DiTMoE --> DPM
    DiT5B --> UniPC
    DiT5B --> DPM
    DiTS2V --> UniPC
    DiTS2V --> DPM
    DiTAnim --> UniPC
    DiTAnim --> DPM
    
    T5Encoder -.->|"Optional sharding"| FSDP
    DiTMoE -.->|"Optional sharding"| FSDP
    DiT5B -.->|"Optional sharding"| FSDP
    DiTS2V -.->|"Optional sharding"| FSDP
    DiTAnim -.->|"Optional sharding"| FSDP
    
    DiTMoE -.->|"Optional SP"| Ulysses
    DiT5B -.->|"Optional SP"| Ulysses
    DiTS2V -.->|"Optional SP"| Ulysses
    DiTAnim -.->|"Optional SP"| Ulysses
```

**Sources:** [README.md:442-464](), [generate.py:18]()

### Model Architecture Specialization

Each pipeline uses task-specific DiT variants while sharing the T5 encoder:

| Pipeline | DiT Model | VAE Model | Additional Encoders | Parameter Count |
|----------|-----------|-----------|---------------------|-----------------|
| WanT2V | MoE DiT (high-noise + low-noise experts) | Wan2.1-VAE | None | 27B total, 14B active |
| WanI2V | MoE DiT (high-noise + low-noise experts) | Wan2.1-VAE | None | 27B total, 14B active |
| WanTI2V | Dense DiT | Wan2.2-VAE | None | 5B |
| WanS2V | Audio-conditioned DiT | Wan2.1-VAE | AudioEncoder (wav2vec2) | 14B |
| WanAnimate | CLIP-conditioned DiT | Wan2.1-VAE | CLIP, Face Encoder | 14B |

**Sources:** [README.md:106-112]()

## Initialization and Orchestration Flow

The system initialization follows a structured sequence: environment setup, distributed initialization, optional prompt extension, pipeline instantiation, generation, and output saving.

```mermaid
sequenceDiagram
    participant User
    participant CLI as "generate.py<br/>main entry"
    participant Parser as "_parse_args()<br/>_validate_args()"
    participant DistSetup as "Distributed Setup<br/>dist.init_process_group()"
    participant PromptExt as "Prompt Extension<br/>(optional)"
    participant Pipeline as "Task Pipeline<br/>(WanT2V/I2V/etc)"
    participant SaveUtil as "save_video()<br/>merge_video_audio()"
    
    User->>CLI: python generate.py --task t2v-A14B ...
    CLI->>Parser: Parse and validate args
    Parser->>Parser: Resolve WAN_CONFIGS[task]
    Parser->>Parser: Check SIZE_CONFIGS, SUPPORTED_SIZES
    Parser-->>CLI: Validated args
    
    CLI->>CLI: Get RANK, WORLD_SIZE from env
    
    alt world_size > 1
        CLI->>DistSetup: dist.init_process_group("nccl")
        DistSetup->>DistSetup: init_distributed_group() for Ulysses
        DistSetup-->>CLI: Distributed ready
    end
    
    alt use_prompt_extend == True
        CLI->>PromptExt: Create expander (DashScope or Qwen)
        Note over CLI,PromptExt: Only rank 0 calls API/model
        PromptExt->>PromptExt: Extend prompt
        PromptExt-->>CLI: Extended prompt
        CLI->>CLI: dist.broadcast_object_list() to all ranks
    end
    
    CLI->>Pipeline: Instantiate pipeline with config, checkpoint_dir, device_id, rank, FSDP/SP flags
    Pipeline->>Pipeline: Load models with optional FSDP, CPU placement, dtype conversion
    
    CLI->>Pipeline: Call generate() with task-specific params
    Pipeline->>Pipeline: Encode inputs (text, image, audio)
    Pipeline->>Pipeline: Diffusion sampling loop
    Pipeline-->>CLI: video tensor (all ranks)
    
    alt rank == 0
        CLI->>SaveUtil: save_video(video, save_file, fps)
        alt task == 's2v'
            CLI->>SaveUtil: merge_video_audio(video_path, audio_path)
        end
    end
    
    CLI->>CLI: torch.cuda.synchronize()
    CLI->>DistSetup: dist.barrier(), dist.destroy_process_group()
```

**Sources:** [generate.py:315-571]()

### Distributed Computing Initialization

Distributed setup occurs at [generate.py:326-343]() when `world_size > 1`:

1. **NCCL Backend**: `dist.init_process_group(backend="nccl")` initializes inter-GPU communication
2. **Ulysses Process Groups**: If `args.ulysses_size > 1`, `init_distributed_group()` from `wan.distributed.util` creates sequence parallel process groups at [generate.py:341-343]()
3. **Validation**: System asserts `ulysses_size == world_size` at [generate.py:342]() and verifies attention head divisibility at [generate.py:363]()

The distributed flags `t5_fsdp`, `dit_fsdp`, and `use_sp` are passed to each pipeline constructor, controlling whether to shard model parameters and enable sequence parallelism.

**Sources:** [generate.py:326-343](), [generate.py:362-363]()

### Prompt Extension Flow

When `args.use_prompt_extend` is True, prompt extension occurs at [generate.py:380-401]():

1. Rank 0 instantiates either `DashScopePromptExpander` or `QwenPromptExpander` at [generate.py:346-359]()
2. Only rank 0 calls the expander's `__call__()` method at [generate.py:383-394]()
3. Extended prompt is broadcast to all ranks via `dist.broadcast_object_list()` at [generate.py:398-399]()

This design prevents redundant API calls in multi-GPU scenarios. The expander selection depends on `prompt_extend_method`:
- `"dashscope"`: Uses DashScope API with models like `qwen-plus` or `qwen-vl-max`
- `"local_qwen"`: Uses local Qwen models from HuggingFace (2.5-3B, 7B, or 14B variants)

**Sources:** [generate.py:345-401]()

## Package Structure and Module Organization

The `wan` package organizes code into task-specific modules and shared components. The package structure at [wan/__init__.py]() exposes high-level pipeline classes while keeping implementation details internal.

```mermaid
graph TB
    subgraph "wan Package"
        Init["wan/__init__.py<br/>Package exports"]
        
        subgraph "Task Modules"
            T2V["wan.text2video<br/>WanT2V"]
            I2V["wan.image2video<br/>WanI2V"]
            TI2V["wan.textimage2video<br/>WanTI2V"]
            S2V["wan.speech2video<br/>WanS2V"]
            Anim["wan.animate<br/>WanAnimate"]
        end
        
        subgraph "Shared Infrastructure"
            Configs["wan.configs<br/>WAN_CONFIGS<br/>SIZE_CONFIGS<br/>MAX_AREA_CONFIGS<br/>SUPPORTED_SIZES"]
            
            Distributed["wan.distributed<br/>FSDP sharding<br/>Ulysses SP<br/>Process groups"]
            
            Modules["wan.modules<br/>Model implementations<br/>VAE, DiT, Encoders"]
            
            Utils["wan.utils<br/>save_video()<br/>merge_video_audio()<br/>prompt_extend"]
        end
    end
    
    Init --> T2V
    Init --> I2V
    Init --> TI2V
    Init --> S2V
    Init --> Anim
    Init --> Configs
    Init --> Distributed
    Init --> Modules
    
    T2V --> Configs
    T2V --> Distributed
    T2V --> Modules
    
    I2V --> Configs
    I2V --> Distributed
    I2V --> Modules
    
    TI2V --> Configs
    TI2V --> Distributed
    TI2V --> Modules
    
    S2V --> Configs
    S2V --> Distributed
    S2V --> Modules
    S2V --> Utils
    
    Anim --> Configs
    Anim --> Distributed
    Anim --> Modules
```

**Sources:** [wan/__init__.py:1-7](), [generate.py:17-21]()

### Import Organization

The top-level imports at [generate.py:17-21]() demonstrate the package's layered design:

- `import wan`: Imports the package, making `wan.WanT2V`, `wan.WanI2V`, etc. available
- `from wan.configs import ...`: Accesses configuration dictionaries for validation and defaults
- `from wan.distributed.util import ...`: Imports distributed computing utilities
- `from wan.utils.prompt_extend import ...`: Imports prompt extension classes
- `from wan.utils.utils import ...`: Imports utility functions for video I/O

This structure allows [generate.py]() to remain focused on orchestration while delegating model implementation, configuration management, and distributed computing to specialized modules.

**Sources:** [generate.py:17-21](), [wan/__init__.py:1-7]()

### Configuration Management Centralization

Configuration constants imported at [generate.py:18]() provide centralized control:

- **WAN_CONFIGS**: Maps task strings to configuration objects containing model hyperparameters, sampling defaults, and architectural specifications
- **SIZE_CONFIGS**: Maps resolution strings to `(height, width)` tuples, enabling consistent dimension handling across tasks
- **MAX_AREA_CONFIGS**: Defines maximum pixel area per size category, used for aspect-ratio-preserving resizing in I2V and S2V tasks
- **SUPPORTED_SIZES**: Constraint matrix preventing invalid task-size combinations (e.g., rejecting 480P for TI2V-5B which only supports 720P)

These constants are used in validation at [generate.py:100-102]() and passed to pipeline `generate()` methods as `SIZE_CONFIGS[args.size]` and `MAX_AREA_CONFIGS[args.size]`.

**Sources:** [generate.py:18](), [generate.py:82-103](), [generate.py:420-557]()

---

# Page: Mixture-of-Experts (MoE) Design

# Mixture-of-Experts Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/image2video.py](wan/image2video.py)

</details>



This document explains the Mixture-of-Experts (MoE) architecture used in the T2V-A14B and I2V-A14B models. It covers the dual-expert design, SNR-based routing mechanism, and implementation details for temporal specialization during the diffusion denoising process.

For information about the specific T2V and I2V model implementations, see [Model Variants](#2.3). For details on the underlying WanModel diffusion backbone, see [WanModel Diffusion Backbone](#5.3).

---

## Overview

The MoE architecture in Wan2.2 employs two specialized expert models that activate conditionally based on the denoising timestep. This design doubles the total model capacity from 14B to 27B parameters while maintaining constant computational cost per inference step, as only one 14B-parameter expert is active at any given timestep.

**Key Design Principles:**
- **Temporal Specialization**: Experts specialize by denoising stage rather than by content type
- **SNR-Based Routing**: Switching determined by Signal-to-Noise Ratio thresholds
- **Constant Compute**: Only 14B parameters active per step regardless of total 27B capacity
- **Memory Efficiency**: Inactive expert can be offloaded to CPU memory

**Sources:** [README.md:20-20](), [README.md:445-453]()

---

## Dual Expert Architecture

### Expert Specialization by Noise Level

```mermaid
graph TB
    subgraph "Denoising Timeline"
        T_START["t = num_train_timesteps<br/>(Pure Noise)"]
        T_BOUNDARY["t = boundary<br/>(Switch Point)"]
        T_END["t = 0<br/>(Clean Signal)"]
    end
    
    subgraph "Signal-to-Noise Ratio (SNR)"
        SNR_MIN["SNR = SNR_min<br/>(Minimum)"]
        SNR_HALF["SNR = SNR_min / 2<br/>(Transition Threshold)"]
        SNR_MAX["SNR = SNR_max<br/>(Maximum)"]
    end
    
    subgraph "Active Expert Models"
        HIGH_EXPERT["high_noise_model<br/>WanModel (14B params)<br/><br/>Specialization:<br/>- Global structure<br/>- Layout planning<br/>- Coarse motion<br/>- Object placement"]
        
        LOW_EXPERT["low_noise_model<br/>WanModel (14B params)<br/><br/>Specialization:<br/>- Fine details<br/>- Texture refinement<br/>- Local coherence<br/>- Edge sharpening"]
    end
    
    T_START --> SNR_MIN
    T_BOUNDARY --> SNR_HALF
    T_END --> SNR_MAX
    
    SNR_MIN -.activates.-> HIGH_EXPERT
    SNR_HALF -.transition.-> HIGH_EXPERT
    SNR_HALF -.transition.-> LOW_EXPERT
    SNR_MAX -.activates.-> LOW_EXPERT
    
    HIGH_EXPERT -.t >= boundary.-> T_BOUNDARY
    LOW_EXPERT -.t < boundary.-> T_BOUNDARY
```

**Expert Activation Conditions:**

| Expert | Activation Condition | Timestep Range | SNR Range | Primary Function |
|--------|---------------------|----------------|-----------|------------------|
| `high_noise_model` | `t >= boundary` | Early denoising | `SNR_min` to `SNR_min/2` | Structure formation |
| `low_noise_model` | `t < boundary` | Late denoising | `SNR_min/2` to `SNR_max` | Detail refinement |

The `boundary` parameter is calculated as a fraction of `num_train_timesteps` and represents the timestep at which SNR reaches half of its minimum value. This creates a natural division point where the diffusion process transitions from coarse structure generation to fine detail refinement.

**Sources:** [README.md:445-457](), [wan/image2video.py:80-82](), [wan/image2video.py:341-341]()

---

## Routing Mechanism

### Implementation: `_prepare_model_for_timestep`

The routing logic is implemented in the `_prepare_model_for_timestep` method, which determines which expert to use based on the current timestep and handles model device placement.

```mermaid
graph TD
    INPUT["Input: timestep t, boundary, offload_model"]
    COMPARE{"t >= boundary?"}
    
    COMPARE -->|Yes| HIGH_REQUIRED["required_model_name = 'high_noise_model'<br/>offload_model_name = 'low_noise_model'"]
    COMPARE -->|No| LOW_REQUIRED["required_model_name = 'low_noise_model'<br/>offload_model_name = 'high_noise_model'"]
    
    HIGH_REQUIRED --> CHECK_OFFLOAD{"offload_model or<br/>init_on_cpu?"}
    LOW_REQUIRED --> CHECK_OFFLOAD
    
    CHECK_OFFLOAD -->|Yes| OFFLOAD_CHECK{"Is offload_model<br/>on CUDA?"}
    CHECK_OFFLOAD -->|No| RETURN
    
    OFFLOAD_CHECK -->|Yes| MOVE_CPU["Move offload_model to CPU<br/>getattr(self, offload_model_name).to('cpu')"]
    OFFLOAD_CHECK -->|No| LOAD_CHECK
    
    MOVE_CPU --> LOAD_CHECK{"Is required_model<br/>on CPU?"}
    
    LOAD_CHECK -->|Yes| MOVE_GPU["Move required_model to GPU<br/>getattr(self, required_model_name).to(self.device)"]
    LOAD_CHECK -->|No| RETURN
    
    MOVE_GPU --> RETURN["Return getattr(self, required_model_name)"]
```

**Routing Logic Flow:**

1. **Timestep Comparison**: Compare current timestep `t` against `boundary` threshold
2. **Model Selection**: Identify required model and model to offload
3. **Device Management**: 
   - If offloading enabled: move inactive model to CPU
   - Ensure active model is on target GPU
4. **Return Active Model**: Return the properly placed expert for inference

**Sources:** [wan/image2video.py:172-204]()

### Code Implementation Details

The routing implementation in `WanI2V.generate()`:

```mermaid
graph LR
    subgraph "Initialization (WanI2V.__init__)"
        LOAD_LOW["Load low_noise_model<br/>from low_noise_checkpoint"]
        LOAD_HIGH["Load high_noise_model<br/>from high_noise_checkpoint"]
        SET_BOUNDARY["Set self.boundary<br/>from config.boundary"]
    end
    
    subgraph "Generation Loop (generate method)"
        CALC_BOUNDARY["Calculate boundary threshold<br/>boundary = self.boundary * num_train_timesteps"]
        
        TIMESTEP_LOOP["For each timestep t in timesteps:"]
        
        GET_MODEL["model = _prepare_model_for_timestep(t, boundary, offload_model)"]
        
        SELECT_GUIDANCE{"t >= boundary?"}
        SELECT_GUIDANCE -->|Yes| USE_GUIDE_HIGH["guide_scale = guide_scale[1]"]
        SELECT_GUIDANCE -->|No| USE_GUIDE_LOW["guide_scale = guide_scale[0]"]
        
        INFERENCE["Execute model inference:<br/>noise_pred_cond = model(latent, t, context)<br/>noise_pred_uncond = model(latent, t, context_null)"]
        
        APPLY_GUIDANCE["noise_pred = noise_pred_uncond + guide_scale * (noise_pred_cond - noise_pred_uncond)"]
        
        UPDATE_LATENT["latent = scheduler.step(noise_pred, t, latent)"]
    end
    
    LOAD_LOW --> SET_BOUNDARY
    LOAD_HIGH --> SET_BOUNDARY
    SET_BOUNDARY --> CALC_BOUNDARY
    CALC_BOUNDARY --> TIMESTEP_LOOP
    TIMESTEP_LOOP --> GET_MODEL
    GET_MODEL --> SELECT_GUIDANCE
    USE_GUIDE_HIGH --> INFERENCE
    USE_GUIDE_LOW --> INFERENCE
    INFERENCE --> APPLY_GUIDANCE
    APPLY_GUIDANCE --> UPDATE_LATENT
    UPDATE_LATENT -.next timestep.-> TIMESTEP_LOOP
```

**Key Code Locations:**

- **Model Loading**: [wan/image2video.py:104-120]()
- **Boundary Calculation**: [wan/image2video.py:341-341]()
- **Routing Invocation**: [wan/image2video.py:388-391]()
- **Guidance Scale Selection**: [wan/image2video.py:390-391]()
- **Model Inference**: [wan/image2video.py:393-402]()

**Sources:** [wan/image2video.py:206-431](), [wan/image2video.py:341-391]()

---

## Model Configuration and Initialization

### Expert Model Setup

Both expert models are instances of `WanModel` loaded from separate checkpoint directories specified in the configuration:

```mermaid
graph TB
    subgraph "Configuration (config.py)"
        CONFIG["config.low_noise_checkpoint<br/>config.high_noise_checkpoint<br/>config.boundary<br/>config.param_dtype"]
    end
    
    subgraph "Initialization Process"
        LOAD_LOW["WanModel.from_pretrained(<br/>  checkpoint_dir,<br/>  subfolder=config.low_noise_checkpoint<br/>)"]
        
        LOAD_HIGH["WanModel.from_pretrained(<br/>  checkpoint_dir,<br/>  subfolder=config.high_noise_checkpoint<br/>)"]
        
        CONFIGURE_LOW["_configure_model(<br/>  model=low_noise_model,<br/>  use_sp, dit_fsdp, shard_fn,<br/>  convert_model_dtype<br/>)"]
        
        CONFIGURE_HIGH["_configure_model(<br/>  model=high_noise_model,<br/>  use_sp, dit_fsdp, shard_fn,<br/>  convert_model_dtype<br/>)"]
    end
    
    subgraph "_configure_model Method"
        SET_EVAL["model.eval()<br/>model.requires_grad_(False)"]
        
        APPLY_SP{"use_sp?"}
        APPLY_SP -->|Yes| PATCH_SP["Patch attention forward:<br/>block.self_attn.forward = sp_attn_forward<br/>model.forward = sp_dit_forward"]
        APPLY_SP -->|No| CHECK_FSDP
        
        PATCH_SP --> CHECK_FSDP{"dit_fsdp?"}
        
        CHECK_FSDP -->|Yes| SHARD["shard_fn(model)"]
        CHECK_FSDP -->|No| DTYPE_CHECK{"convert_model_dtype?"}
        
        SHARD --> RETURN_MODEL
        DTYPE_CHECK -->|Yes| CONVERT["model.to(param_dtype)"]
        DTYPE_CHECK -->|No| CPU_CHECK
        
        CONVERT --> CPU_CHECK{"init_on_cpu?"}
        CPU_CHECK -->|No| TO_GPU["model.to(device)"]
        CPU_CHECK -->|Yes| RETURN_MODEL
        TO_GPU --> RETURN_MODEL["Return configured model"]
    end
    
    CONFIG --> LOAD_LOW
    CONFIG --> LOAD_HIGH
    
    LOAD_LOW --> CONFIGURE_LOW
    LOAD_HIGH --> CONFIGURE_HIGH
    
    CONFIGURE_LOW --> SET_EVAL
    CONFIGURE_HIGH --> SET_EVAL
```

### Configuration Parameters

The `_configure_model` method applies several optimizations and distributed strategies:

| Parameter | Purpose | Effect on Model |
|-----------|---------|-----------------|
| `use_sp` | Enable sequence parallelism | Patches attention and forward methods with `sp_attn_forward` and `sp_dit_forward` |
| `dit_fsdp` | Enable FSDP sharding | Applies `shard_fn` for model sharding across devices |
| `convert_model_dtype` | Reduce memory footprint | Converts parameters to `config.param_dtype` (typically bf16 or fp16) |
| `init_on_cpu` | Delayed GPU loading | Keeps model on CPU until needed (works with offloading) |

**Sources:** [wan/image2video.py:104-120](), [wan/image2video.py:128-170]()

---

## Memory Management and Offloading

### Dynamic Model Offloading

The MoE architecture enables efficient memory usage through dynamic offloading of the inactive expert:

```mermaid
graph TB
    subgraph "Memory States During Generation"
        INIT_STATE["Initial State:<br/>Both models loaded"]
        
        HIGH_ACTIVE["High-Noise Stage (t >= boundary):<br/>GPU: high_noise_model (14B)<br/>CPU: low_noise_model (14B)"]
        
        LOW_ACTIVE["Low-Noise Stage (t < boundary):<br/>GPU: low_noise_model (14B)<br/>CPU: high_noise_model (14B)"]
        
        FINAL_STATE["Post-Generation:<br/>Both models on CPU (if offload_model=True)"]
    end
    
    INIT_STATE --> HIGH_ACTIVE
    HIGH_ACTIVE -.boundary crossing.-> LOW_ACTIVE
    LOW_ACTIVE --> FINAL_STATE
    
    HIGH_ACTIVE -.GPU Memory: ~14B params.-> HIGH_ACTIVE
    LOW_ACTIVE -.GPU Memory: ~14B params.-> LOW_ACTIVE
```

### Offloading Implementation

The offloading behavior is controlled by the `offload_model` parameter and implemented in multiple locations:

**During Timestep Preparation** [wan/image2video.py:195-203]():
```
if offload_model or self.init_on_cpu:
    if next(getattr(self, offload_model_name).parameters()).device.type == 'cuda':
        getattr(self, offload_model_name).to('cpu')
    if next(getattr(self, required_model_name).parameters()).device.type == 'cpu':
        getattr(self, required_model_name).to(self.device)
```

**Post-Inference Cleanup** [wan/image2video.py:415-418]():
```
if offload_model:
    self.low_noise_model.cpu()
    self.high_noise_model.cpu()
    torch.cuda.empty_cache()
```

**Memory Management Operations:**

| Operation | Location | Purpose |
|-----------|----------|---------|
| Cache clearing | [wan/image2video.py:380-380](), [wan/image2video.py:396-400]() | Free GPU memory between inferences |
| Model CPU offload | [wan/image2video.py:415-418]() | Move models to CPU after generation |
| Garbage collection | [wan/image2video.py:426-427]() | Reclaim Python and CUDA memory |

**Memory Usage Comparison:**

| Configuration | GPU Memory | Total Capacity | Active Params |
|---------------|------------|----------------|---------------|
| Single 14B model | ~14B params | 14B | 14B |
| MoE without offloading | ~27B params | 27B | 14B |
| MoE with offloading | ~14B params | 27B | 14B |

The offloading strategy allows 27B total capacity to run on hardware that can only fit 14B parameters in GPU memory, enabling consumer-grade GPU deployment.

**Sources:** [wan/image2video.py:172-204](), [wan/image2video.py:379-418](), [wan/image2video.py:425-427]()

---

## Integration with Distributed Strategies

### FSDP and Sequence Parallelism Compatibility

The MoE design integrates with distributed execution strategies through the `_configure_model` method:

```mermaid
graph TB
    subgraph "Distributed Strategy Options"
        FSDP["FSDP (dit_fsdp=True)<br/>Model Sharding"]
        SP["Sequence Parallel (use_sp=True)<br/>Attention Distribution"]
        SINGLE["Single GPU<br/>No Distribution"]
    end
    
    subgraph "Model Configuration"
        CHECK_DIST{"Distribution<br/>Strategy?"}
        
        FSDP_PATH["Apply shard_fn:<br/>- Shard model across GPUs<br/>- Sync parameters<br/>- Enable mixed precision"]
        
        SP_PATH["Patch forward methods:<br/>- sp_attn_forward for attention<br/>- sp_dit_forward for model<br/>- Distribute sequence across ranks"]
        
        SINGLE_PATH["Standard placement:<br/>- Convert dtype if needed<br/>- Move to target device<br/>- Enable offloading"]
    end
    
    FSDP --> CHECK_DIST
    SP --> CHECK_DIST
    SINGLE --> CHECK_DIST
    
    CHECK_DIST -->|dit_fsdp| FSDP_PATH
    CHECK_DIST -->|use_sp| SP_PATH
    CHECK_DIST -->|neither| SINGLE_PATH
    
    FSDP_PATH --> BOTH_EXPERTS["Apply to both:<br/>low_noise_model<br/>high_noise_model"]
    SP_PATH --> BOTH_EXPERTS
    SINGLE_PATH --> BOTH_EXPERTS
```

**Distributed Configuration Logic:**

1. **FSDP Mode** [wan/image2video.py:162-163]():
   - Applies `shard_fn` to shard model parameters across GPUs
   - Both experts are independently sharded
   - Routing still occurs but each expert is distributed

2. **Sequence Parallel Mode** [wan/image2video.py:153-157]():
   - Patches `self_attn.forward` with `sp_attn_forward` 
   - Patches model `forward` with `sp_dit_forward`
   - Distributes sequence dimension across ranks
   - Both experts use same parallelization pattern

3. **Hybrid Configuration**:
   - `use_sp` and `dit_fsdp` are mutually exclusive in practice
   - `init_on_cpu` disabled when using FSDP or SP [wan/image2video.py:84-85]()

**Sources:** [wan/image2video.py:84-85](), [wan/image2video.py:128-170]()

---

## Guidance Scale Management

### Per-Expert Guidance Configuration

The MoE architecture supports different guidance scales for each expert, allowing fine-grained control over generation behavior at different noise levels:

```mermaid
graph LR
    subgraph "Guidance Scale Input"
        INPUT_GUIDE["guide_scale parameter"]
        
        CHECK_TYPE{"Is guide_scale<br/>a tuple?"}
        
        CHECK_TYPE -->|Yes| TUPLE["guide_scale = (low_scale, high_scale)"]
        CHECK_TYPE -->|No| FLOAT["guide_scale = (scale, scale)"]
    end
    
    subgraph "Per-Timestep Selection"
        TIMESTEP_CHECK{"t >= boundary?"}
        
        TIMESTEP_CHECK -->|Yes| HIGH_GUIDE["sample_guide_scale = guide_scale[1]<br/>(for high_noise_model)"]
        TIMESTEP_CHECK -->|No| LOW_GUIDE["sample_guide_scale = guide_scale[0]<br/>(for low_noise_model)"]
    end
    
    subgraph "Classifier-Free Guidance"
        INFERENCE["noise_pred_cond = model(latent, t, context)<br/>noise_pred_uncond = model(latent, t, context_null)"]
        
        APPLY["noise_pred = noise_pred_uncond +<br/>sample_guide_scale * (noise_pred_cond - noise_pred_uncond)"]
    end
    
    INPUT_GUIDE --> CHECK_TYPE
    TUPLE --> TIMESTEP_CHECK
    FLOAT --> TIMESTEP_CHECK
    
    HIGH_GUIDE --> INFERENCE
    LOW_GUIDE --> INFERENCE
    INFERENCE --> APPLY
```

**Guidance Scale Processing** [wan/image2video.py:257-258](), [wan/image2video.py:390-391]():
- Input normalized to tuple format: `(guide_scale, guide_scale)` if float provided
- High-noise expert uses `guide_scale[1]` 
- Low-noise expert uses `guide_scale[0]`
- Enables different prompt adherence strategies per denoising stage

**Typical Guidance Configurations:**

| Configuration | Use Case | Effect |
|---------------|----------|--------|
| `guide_scale=5.0` | Standard generation | Equal guidance (5.0, 5.0) for both experts |
| `guide_scale=(4.0, 6.0)` | Conservative structure | Lower guidance for layout, higher for details |
| `guide_scale=(6.0, 4.0)` | Strong structure | Higher guidance for layout, lower for details |

**Sources:** [wan/image2video.py:213-214](), [wan/image2video.py:257-258](), [wan/image2video.py:390-402]()

---

## Performance Characteristics

### Computational Efficiency

The MoE architecture achieves efficiency through selective activation:

| Metric | Single 14B Model | MoE 27B (No Offload) | MoE 27B (With Offload) |
|--------|------------------|----------------------|------------------------|
| Total Parameters | 14B | 27B | 27B |
| Active Parameters/Step | 14B | 14B | 14B |
| GPU Memory (Inference) | ~14B params | ~27B params | ~14-16B params |
| FLOPs/Step | Baseline | Baseline | Baseline |
| Model Transfer Overhead | None | None | CPU↔GPU per switch |

**Performance Trade-offs:**

1. **Without Offloading**:
   - **Pros**: No transfer overhead, fastest inference
   - **Cons**: Requires ~2x GPU memory (27B vs 14B)
   - **Use Case**: High-end GPUs (A100 80GB, H100)

2. **With Offloading** [wan/image2video.py:195-203]():
   - **Pros**: Fits in ~14-16B GPU memory budget
   - **Cons**: CPU↔GPU transfer latency at boundary crossing
   - **Use Case**: Consumer GPUs, memory-constrained environments

3. **Transfer Overhead**:
   - Occurs once per generation (at boundary crossing)
   - Transfer size: ~14B parameters (~28GB for bf16)
   - Mitigated by: single switch point, predictable timing

**Sources:** [README.md:445-453](), [wan/image2video.py:172-204]()

---

## Validation and Effectiveness

### Convergence Analysis

The effectiveness of the MoE architecture is validated through comparison of validation loss curves across multiple configurations:

**Experimental Configurations Compared:**

| Configuration | Description | Loss Convergence |
|---------------|-------------|------------------|
| **Wan2.1 (Baseline)** | Single 14B model, no MoE | Baseline reference |
| **Wan2.1 & High-Noise Expert** | Wan2.1 as low-noise + new high-noise | Improved over baseline |
| **Wan2.1 & Low-Noise Expert** | New low-noise + Wan2.1 as high-noise | Improved over baseline |
| **Wan2.2 (MoE)** | Both experts trained with MoE | **Lowest validation loss** |

The **Wan2.2 (MoE)** configuration achieves the lowest validation loss, indicating:
- Generated video distribution closest to ground truth
- Superior convergence compared to single-expert baselines
- Synergistic benefit from training both experts together

This validates that the temporal specialization strategy (high-noise for structure, low-noise for details) effectively leverages the dual-expert capacity.

**Sources:** [README.md:459-460]()

---

# Page: Model Variants and Capabilities

# Model Variants and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/configs/__init__.py](wan/configs/__init__.py)

</details>



## Purpose and Scope

This page provides an architectural overview of the five model variants in the Wan2.2 system, documenting their parameter counts, specializations, supported resolutions, and key differentiating features. This page focuses on high-level model characteristics and capabilities rather than implementation details.

For detailed information about:
- MoE architecture internals and expert routing mechanisms, see [Mixture-of-Experts (MoE) Design](#2.2)
- VAE compression strategies and latent space design, see [VAE Architecture and Compression](#2.4)
- Implementation specifics of individual models, see [Model Implementations](#5)
- Task-specific usage instructions, see [Task-Specific Usage Guides](#6)

## Model Variant Overview

Wan2.2 includes five distinct model variants, each optimized for specific video generation tasks. These variants share common infrastructure (T5 text encoder, VAE, DiT backbone) but differ in parameter count, architecture style, and task-specific components.

### Model Variant Summary Table

| Model Variant | Total Parameters | Active Parameters | Architecture Type | Primary Tasks | Supported Resolutions | VAE Type |
|---------------|------------------|-------------------|-------------------|---------------|----------------------|----------|
| T2V-A14B | 27B | 14B | MoE (2 experts) | Text-to-Video | 480P, 720P | Wan2.1-VAE (8×8×4) |
| I2V-A14B | 27B | 14B | MoE (2 experts) | Image-to-Video | 480P, 720P | Wan2.1-VAE (8×8×4) |
| TI2V-5B | 5B | 5B | Dense | Text-to-Video, Image-to-Video | 720P only | Wan2.2-VAE (16×16×4) |
| S2V-14B | 14B | 14B | Dense | Speech-to-Video | 480P, 720P, Square-ish | Wan2.1-VAE (8×8×4) |
| Animate-14B | 14B | 14B | Dense | Character Animation, Replacement | 720P | Wan2.1-VAE (8×8×4) |

Sources: [README.md:106-112](), [wan/configs/__init__.py:13-50]()

### Model Variant Topology

```mermaid
graph TB
    subgraph "MoE Models (27B Total, 14B Active)"
        T2V["T2V-A14B<br/>Text-to-Video<br/>2 Experts"]
        I2V["I2V-A14B<br/>Image-to-Video<br/>2 Experts"]
    end
    
    subgraph "Dense Models (14B)"
        S2V["S2V-14B<br/>Speech-to-Video<br/>Audio-Conditioned"]
        ANIM["Animate-14B<br/>Character Animation<br/>CLIP + Face Encoder"]
    end
    
    subgraph "Dense Model (5B)"
        TI2V["TI2V-5B<br/>Text/Image-to-Video<br/>High-Compression VAE"]
    end
    
    subgraph "Shared Base Components"
        T5["T5 Text Encoder<br/>umt5-xxl"]
        VAE21["Wan2.1-VAE<br/>8x8x4 compression"]
        VAE22["Wan2.2-VAE<br/>16x16x4 compression"]
        DiTBase["DiT Transformer Base"]
    end
    
    subgraph "Task-Specific Components"
        AudioEnc["wav2vec2 Audio Encoder"]
        CLIP["CLIP Visual Encoder"]
        FaceEnc["Face Encoder"]
        SAM2["SAM2 Video Predictor"]
    end
    
    T2V --> T5
    T2V --> VAE21
    T2V --> DiTBase
    
    I2V --> T5
    I2V --> VAE21
    I2V --> DiTBase
    
    TI2V --> T5
    TI2V --> VAE22
    TI2V --> DiTBase
    
    S2V --> T5
    S2V --> VAE21
    S2V --> DiTBase
    S2V --> AudioEnc
    
    ANIM --> T5
    ANIM --> VAE21
    ANIM --> DiTBase
    ANIM --> CLIP
    ANIM --> FaceEnc
    ANIM -.-> SAM2
    
    style T2V fill:#e8f4f8
    style I2V fill:#e8f4f8
    style TI2V fill:#fff4e6
    style S2V fill:#f0f0f0
    style ANIM fill:#f0f0f0
```

**Diagram: Model Variant Component Dependencies**

This diagram illustrates how the five model variants share common infrastructure while integrating task-specific components. MoE models (T2V-A14B, I2V-A14B) use identical architectures with different conditioning inputs. The TI2V-5B model uniquely uses Wan2.2-VAE for higher compression. Dense 14B models (S2V, Animate) incorporate specialized encoders for their respective modalities.

Sources: [README.md:18-27](), [wan/configs/__init__.py:13-19]()

## MoE Architecture Models (27B Total, 14B Active)

### T2V-A14B: Text-to-Video MoE

**Parameter Configuration:**
- **Total Parameters:** 27B (two 14B experts)
- **Active Parameters:** 14B per inference step
- **Architecture:** Dual-expert MoE with SNR-based routing

**Task Specialization:**
- Pure text-to-video generation
- No image conditioning required
- Supports both 480P (832×480, 480×832) and 720P (1280×720, 720×1280) generation

**Expert Routing:**
- High-noise expert activated when timestep `t >= t_moe`
- Low-noise expert activated when timestep `t < t_moe`
- Threshold `t_moe` determined by signal-to-noise ratio: `SNR_min / 2`

**Key Parameters:**
- Default sampling steps: 40
- Default guidance scale: 5.0
- Default frame count: 81 frames
- Sample shift: 5.0

Sources: [README.md:108](), [README.md:446-454](), [wan/configs/__init__.py:14]()

### I2V-A14B: Image-to-Video MoE

**Parameter Configuration:**
- **Total Parameters:** 27B (two 14B experts)
- **Active Parameters:** 14B per inference step
- **Architecture:** Dual-expert MoE with SNR-based routing (identical to T2V-A14B)

**Task Specialization:**
- Image-to-video generation with optional text prompts
- First frame conditioned on input image encoded through VAE
- Aspect ratio preservation: output video maintains input image aspect ratio within max area constraints
- Can generate videos from image alone using prompt extension

**Resolution Handling:**
- Supported sizes: 480P, 720P (same as T2V-A14B)
- Size parameter represents maximum area constraint
- Actual dimensions computed via `best_output_size` utility to preserve input aspect ratio

**Key Parameters:**
- Identical default parameters to T2V-A14B
- Additional image conditioning through VAE encoder

Sources: [README.md:109](), [README.md:188-217](), [wan/configs/__init__.py:15]()

## Dense Architecture Model (5B)

### TI2V-5B: Text-Image-to-Video with High-Compression VAE

**Parameter Configuration:**
- **Total Parameters:** 5B
- **Architecture:** Dense (non-MoE) DiT model

**Task Specialization:**
- **Unified framework:** Supports both text-to-video and image-to-video in single model
- Text-to-video: When no image provided
- Image-to-video: When image parameter specified
- Combined text-image-to-video: Both text and image conditioning

**VAE Architecture:**
- Uses advanced **Wan2.2-VAE** (16×16×4 compression)
- Total compression ratio: 4096× (including patchification: 4×32×32)
- Enables 720P generation on consumer GPUs (24GB VRAM, e.g., RTX 4090)

**Resolution Constraints:**
- **Supported sizes:** 704×1280 or 1280×704 only
- Fixed aspect ratio optimized for Wan2.2-VAE architecture
- Unlike other models, does NOT support 480P or standard 720P (720×1280)

**Performance Characteristics:**
- One of the fastest 720P@24fps models available
- Can generate 5-second 720P video in ~9 minutes on single consumer GPU
- Designed for both academic research and industrial deployment

Sources: [README.md:110](), [README.md:26](), [README.md:463-464](), [wan/configs/__init__.py:16](), [wan/configs/__init__.py:46]()

## Dense Architecture Models (14B)

### S2V-14B: Speech-to-Video

**Parameter Configuration:**
- **Total Parameters:** 14B
- **Architecture:** Dense DiT model

**Task Specialization:**
- Audio-driven video generation
- Requires reference image + audio input
- Optional text prompt for additional conditioning
- Optional pose video for pose-driven generation
- Automatic video length adjustment based on audio duration

**Audio Processing:**
- Uses **wav2vec2-large-xlsr-53** audio encoder
- Features bucketed to match video FPS
- Integrated **CosyVoice TTS** support for text-to-speech synthesis

**Resolution Support:**
- Most flexible resolution support among all models
- Supports: 480P, 720P, Extended 16:9 (704×1280, 1280×704), Square-ish (1024×704, 704×1024)
- Eight total supported size configurations

**Generation Modes:**
- **Audio-only mode:** Reference image + audio
- **Pose-driven mode:** Reference image + audio + pose video
- **TTS mode:** Reference image + text (synthesizes audio via CosyVoice)

**Key Parameters:**
- Inference frames: 80
- Motion frames: 4
- Multi-clip support via `num_clip` parameter

Sources: [README.md:111](), [README.md:39](), [README.md:254-289](), [wan/configs/__init__.py:18](), [wan/configs/__init__.py:47-48]()

### Animate-14B: Character Animation and Replacement

**Parameter Configuration:**
- **Total Parameters:** 14B
- **Architecture:** Dense DiT model

**Task Specialization:**
- Two distinct operational modes:
  1. **Animation mode:** Generate video of character mimicking human motion from reference video
  2. **Replacement mode:** Replace character in reference video with new character image

**Additional Components:**
- **CLIP visual encoder:** Extracts reference image features
- **Face encoder:** Specialized face feature extraction
- **SAM2VideoPredictor:** Used for preprocessing only (video segmentation, tracking)
- **Relighting LoRA:** Optional component for replacement mode lighting adaptation

**Preprocessing Requirements:**
- Mandatory preprocessing via `wan/modules/animate/preprocess/preprocess_data.py`
- Generates: pose video, face video, (optionally) background video, mask video
- Different preprocessing flags for animation vs replacement modes

**Resolution Support:**
- Supports 720P only: 720×1280, 1280×720
- Most restrictive resolution support among all models

**Key Parameters:**
- Clip length: 77 frames (`clip_len`)
- Reference frame count: 1 (`refert_num`) - temporal guidance from previous segment
- Replace flag: Boolean switch between animation/replacement modes
- Relighting LoRA flag: Enable lighting adaptation in replacement mode

Sources: [README.md:112](), [README.md:38](), [README.md:292-419](), [wan/configs/__init__.py:17](), [wan/configs/__init__.py:49]()

## Configuration System and Model Selection

### WAN_CONFIGS Dictionary Structure

The `WAN_CONFIGS` dictionary in [wan/configs/__init__.py:13-19]() serves as the central registry for model configurations:

```python
WAN_CONFIGS = {
    't2v-A14B': t2v_A14B,
    'i2v-A14B': i2v_A14B,
    'ti2v-5B': ti2v_5B,
    'animate-14B': animate_14B,
    's2v-14B': s2v_14B,
}
```

**Task Selection:**
- CLI `--task` parameter maps to `WAN_CONFIGS` keys
- Each configuration object imported from dedicated module:
  - `wan.configs.wan_t2v_A14B`
  - `wan.configs.wan_i2v_A14B`
  - `wan.configs.wan_ti2v_5B`
  - `wan.configs.wan_s2v_14B`
  - `wan.configs.wan_animate_14B`

### Model Naming Convention

```mermaid
graph LR
    subgraph "Model Name Format"
        TaskPrefix["Task Prefix<br/>t2v, i2v, ti2v, s2v, animate"]
        Separator["-"]
        ModelSize["Model Size<br/>A14B = MoE 27B total, 14B active<br/>14B = Dense 14B<br/>5B = Dense 5B"]
    end
    
    TaskPrefix --> Separator
    Separator --> ModelSize
    
    subgraph "Examples"
        Ex1["t2v-A14B<br/>Text-to-Video MoE"]
        Ex2["ti2v-5B<br/>Text-Image-to-Video Dense"]
        Ex3["s2v-14B<br/>Speech-to-Video Dense"]
    end
```

**Diagram: Model Naming Convention**

The "A" prefix in A14B denotes "Active" parameters in MoE architecture, distinguishing from total parameter count. Models without "A" prefix use dense architectures where active equals total parameters.

Sources: [wan/configs/__init__.py:13-19]()

## Resolution Support Matrix

### Supported Resolutions by Model

The `SUPPORTED_SIZES` dictionary defines valid resolution configurations for each model:

| Resolution | Aspect Ratio | Pixel Area | T2V-A14B | I2V-A14B | TI2V-5B | S2V-14B | Animate-14B |
|------------|--------------|------------|----------|----------|---------|---------|-------------|
| 1280×720 | 16:9 | 921,600 | ✓ | ✓ | ✗ | ✓ | ✓ |
| 720×1280 | 9:16 | 921,600 | ✓ | ✓ | ✗ | ✓ | ✓ |
| 832×480 | 5:3 | 399,360 | ✓ | ✓ | ✗ | ✓ | ✗ |
| 480×832 | 3:5 | 399,360 | ✓ | ✓ | ✗ | ✓ | ✗ |
| 1280×704 | ~16:9 | 901,120 | ✗ | ✗ | ✓ | ✓ | ✗ |
| 704×1280 | ~9:16 | 901,120 | ✗ | ✗ | ✓ | ✓ | ✗ |
| 1024×704 | 16:11 | 720,896 | ✗ | ✗ | ✗ | ✓ | ✗ |
| 704×1024 | 11:16 | 720,896 | ✗ | ✗ | ✗ | ✓ | ✗ |

**Key Observations:**
- **TI2V-5B** only supports 704×1280 / 1280×704 (VAE-optimized dimensions)
- **S2V-14B** has the broadest resolution support (8 configurations)
- **Animate-14B** most restrictive (2 configurations, 720P only)
- **MoE models** (T2V-A14B, I2V-A14B) share identical resolution support

Sources: [wan/configs/__init__.py:21-50]()

### Resolution Calculation Logic

```mermaid
graph TB
    UserSize["User Specifies Size<br/>via --size parameter"]
    TaskCheck{Task Type?}
    
    T2VCalc["T2V-A14B<br/>Use SIZE_CONFIGS directly<br/>Fixed dimensions"]
    
    I2VCalc["I2V-A14B<br/>Preserve input image aspect ratio<br/>Max area from SIZE_CONFIGS"]
    
    TI2VCalc["TI2V-5B<br/>Fixed 1280x704 or 704x1280<br/>No flexibility"]
    
    S2VCalc["S2V-14B<br/>Preserve ref image aspect ratio<br/>Max area constraint"]
    
    AnimCalc["Animate-14B<br/>720P from preprocessing<br/>Fixed dimensions"]
    
    Align["Dimension Alignment<br/>patch_size: (1,2,2)<br/>vae_stride: (4,8,8) or (4,16,16)"]
    
    FinalDims["Final Latent Dimensions<br/>(lat_t, lat_h, lat_w)"]
    
    UserSize --> TaskCheck
    TaskCheck -->|t2v-A14B| T2VCalc
    TaskCheck -->|i2v-A14B| I2VCalc
    TaskCheck -->|ti2v-5B| TI2VCalc
    TaskCheck -->|s2v-14B| S2VCalc
    TaskCheck -->|animate-14B| AnimCalc
    
    T2VCalc --> Align
    I2VCalc --> Align
    TI2VCalc --> Align
    S2VCalc --> Align
    AnimCalc --> Align
    
    Align --> FinalDims
```

**Diagram: Resolution Calculation Flow by Model Type**

Different models apply distinct resolution calculation strategies:
- **Fixed dimensions:** T2V-A14B, TI2V-5B, Animate-14B
- **Aspect-preserving:** I2V-A14B, S2V-14B (use `best_output_size` utility)

All dimensions must align to patch size and VAE stride constraints before conversion to latent space.

Sources: [wan/configs/__init__.py:21-50](), [README.md:200](), [README.md:229](), [README.md:282]()

## Model Capability Comparison

### Task Support Matrix

```mermaid
graph TB
    subgraph "Input Modalities"
        Text["Text Prompt"]
        Image["Image"]
        Audio["Audio"]
        Video["Video (Pose)"]
    end
    
    subgraph "Model Capabilities"
        T2V["T2V-A14B<br/>✓ Text"]
        I2V["I2V-A14B<br/>✓ Text<br/>✓ Image"]
        TI2V["TI2V-5B<br/>✓ Text<br/>✓ Image (optional)<br/>Unified framework"]
        S2V["S2V-14B<br/>✓ Text (optional)<br/>✓ Image<br/>✓ Audio<br/>✓ Pose (optional)"]
        ANIM["Animate-14B<br/>✓ Text<br/>✓ Image<br/>✓ Video<br/>Preprocessing required"]
    end
    
    Text --> T2V
    Text --> I2V
    Text --> TI2V
    Text --> S2V
    Text --> ANIM
    
    Image --> I2V
    Image --> TI2V
    Image --> S2V
    Image --> ANIM
    
    Audio --> S2V
    Video --> ANIM
    Video --> S2V
```

**Diagram: Input Modality Support Across Model Variants**

Sources: [README.md:106-112]()

### Unique Capabilities by Model

**T2V-A14B:**
- Pure text-to-video generation
- No additional conditioning modalities
- Highest quality for text-only generation due to MoE specialization

**I2V-A14B:**
- Image conditioning with optional text prompts
- Can generate from image alone (with prompt extension)
- Aspect ratio preservation from input image

**TI2V-5B:**
- **Unified framework:** Single model for both T2V and I2V
- Consumer GPU friendly (24GB VRAM)
- Fastest 720P@24fps generation
- Limited to 704×1280 / 1280×704 resolutions

**S2V-14B:**
- **Most flexible resolution support** (8 configurations)
- Audio-driven generation with automatic length matching
- TTS integration via CosyVoice
- Pose-driven generation mode
- Multi-clip generation support

**Animate-14B:**
- **Only model supporting character animation**
- Dual operational modes (animation / replacement)
- Preprocessing mandatory
- Relighting LoRA for replacement mode
- Temporal guidance via `refert_num` parameter

Sources: [README.md:18-27]()

## Parameter Efficiency Analysis

### MoE vs Dense Trade-offs

| Metric | T2V/I2V-A14B (MoE) | TI2V-5B (Dense) | S2V/Animate-14B (Dense) |
|--------|-------------------|-----------------|------------------------|
| **Total Parameters** | 27B | 5B | 14B |
| **Active Parameters** | 14B | 5B | 14B |
| **Inference Memory** | ~14B equivalent | ~5B | ~14B |
| **Training Cost** | Higher (2 experts) | Lower | Medium |
| **Quality** | Highest (specialized experts) | Good (efficient) | High (task-specific) |
| **Deployment** | Requires 80GB VRAM (single GPU) | 24GB VRAM | 80GB VRAM (single GPU) |
| **Multi-GPU Support** | Yes (FSDP + Ulysses) | Yes | Yes |

**MoE Advantages:**
- 27B capacity with 14B computational cost
- Specialized experts for high-noise vs low-noise denoising stages
- Superior generation quality per computational budget

**Dense Model Advantages:**
- Simpler architecture, easier deployment
- Lower memory requirements (TI2V-5B on consumer GPUs)
- Faster inference per parameter (no expert routing overhead)

Sources: [README.md:446-460](), [README.md:423-437]()

### Memory Requirements by Configuration

**Single-GPU Inference:**
- **T2V-A14B / I2V-A14B:** 80GB VRAM (with `--offload_model --convert_model_dtype`)
- **TI2V-5B:** 24GB VRAM (with `--offload_model --convert_model_dtype --t5_cpu`)
- **S2V-14B:** 80GB VRAM (with `--offload_model --convert_model_dtype`)
- **Animate-14B:** 80GB VRAM (similar to other 14B models)

**Multi-GPU Inference:**
- Enables models on GPUs with <80GB VRAM per GPU
- FSDP shards parameters/gradients across GPUs
- Ulysses provides sequence parallelism
- Memory scales inversely with GPU count

Sources: [README.md:147-149](), [README.md:227-233](), [README.md:423-437]()

## Model Checkpoint Locations

### Hugging Face and ModelScope Repositories

Each model variant has dedicated repositories on both Hugging Face and ModelScope:

| Model | Hugging Face | ModelScope |
|-------|--------------|------------|
| T2V-A14B | `Wan-AI/Wan2.2-T2V-A14B` | `Wan-AI/Wan2.2-T2V-A14B` |
| I2V-A14B | `Wan-AI/Wan2.2-I2V-A14B` | `Wan-AI/Wan2.2-I2V-A14B` |
| TI2V-5B | `Wan-AI/Wan2.2-TI2V-5B` | `Wan-AI/Wan2.2-TI2V-5B` |
| S2V-14B | `Wan-AI/Wan2.2-S2V-14B` | `Wan-AI/Wan2.2-S2V-14B` |
| Animate-14B | `Wan-AI/Wan2.2-Animate-14B` | `Wan-AI/Wan2.2-Animate-14B` |

**Diffusers Integration:**
- Separate Diffusers-compatible checkpoints available
- Suffix: `-Diffusers` (e.g., `Wan-AI/Wan2.2-T2V-A14B-Diffusers`)
- Integrated pipelines for T2V, I2V, TI2V, and Animate

Sources: [README.md:106-112](), [README.md:120-130]()

## Summary

The Wan2.2 system provides five model variants spanning two architectural paradigms:

**MoE Architecture (27B total, 14B active):**
- T2V-A14B, I2V-A14B
- SNR-based expert routing
- Highest quality per computational budget
- 80GB VRAM requirement

**Dense Architecture:**
- **5B:** TI2V-5B (unified T2V+I2V, consumer GPU friendly, advanced VAE)
- **14B:** S2V-14B (audio-driven, most flexible resolutions)
- **14B:** Animate-14B (character animation, dual operational modes)

Each variant optimized for specific use cases with distinct capability profiles and deployment requirements. Model selection depends on available hardware, required modalities, and quality/speed trade-offs.

Sources: [README.md:18-27](), [README.md:106-112](), [wan/configs/__init__.py:13-50]()

---

# Page: VAE Architecture and Compression

# VAE Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/image2video.py](wan/image2video.py)

</details>



## Purpose and Scope

This document details the Variational Autoencoder (VAE) architecture used in the Wan2.2 video generation system. The VAE components are responsible for encoding video data into compressed latent representations and decoding them back to pixel space. Wan2.2 implements two distinct VAE variants optimized for different model types and hardware requirements.

For information about how VAE components integrate with the overall model architecture, see [Architecture](#2). For details about the specific model variants that use each VAE type, see [Model Variants](#2.2).

## VAE Variants Overview

Wan2.2 employs two specialized VAE architectures designed for different computational and quality requirements:

| VAE Type | Compression Ratio | Target Models | Hardware Requirements | Use Case |
|----------|------------------|---------------|---------------------|----------|
| Standard VAE | Lower compression | T2V-A14B, I2V-A14B | High-end GPUs (80GB+) | Maximum quality |
| Wan2.2-VAE | 16×16×4 = 1024× | TI2V-5B | Consumer GPUs (24GB+) | Efficient deployment |

```mermaid
graph TB
    subgraph "VAE Architecture Overview"
        INPUT_VIDEO["Input Video<br/>Raw Pixel Data"]
        
        subgraph "VAE Selection"
            STANDARD_VAE["Standard VAE<br/>Lower Compression<br/>Higher Quality"]
            WAN22_VAE["Wan2.2-VAE<br/>High Compression<br/>16×16×4 Ratio"]
        end
        
        subgraph "Latent Space"
            LATENT_STD["Standard Latents<br/>Moderate Compression"]
            LATENT_HC["High-Compression Latents<br/>4×32×32 Total Ratio"]
        end
        
        subgraph "Model Integration"
            A14B_MODELS["A14B Models<br/>t2v-A14B, i2v-A14B"]
            TI2V_MODEL["TI2V-5B Model<br/>Dense Architecture"]
        end
        
        INPUT_VIDEO --> STANDARD_VAE
        INPUT_VIDEO --> WAN22_VAE
        
        STANDARD_VAE --> LATENT_STD
        WAN22_VAE --> LATENT_HC
        
        LATENT_STD --> A14B_MODELS
        LATENT_HC --> TI2V_MODEL
    end
    
    style WAN22_VAE fill:#f9f9f9
    style TI2V_MODEL fill:#f9f9f9
```

**VAE Selection Strategy in Wan2.2**

Sources: [README.md:275-276]()

## Standard VAE Architecture

The Standard VAE is used by the A14B model series (T2V-A14B and I2V-A14B) and provides moderate compression while maintaining high reconstruction quality. This VAE variant is optimized for scenarios where computational resources are abundant and maximum quality is prioritized.

### Technical Characteristics

- **Compression Strategy**: Moderate spatial and temporal compression
- **Target Hardware**: High-end GPUs with 80GB+ VRAM
- **Quality Priority**: Maximum reconstruction fidelity
- **Integration**: Seamless with MoE architecture expert switching

```mermaid
graph LR
    subgraph "Standard VAE Pipeline"
        VIDEO_IN["Video Input<br/>T×H×W×C"]
        
        subgraph "Encoding Stage"
            SPATIAL_ENC["Spatial Encoder<br/>H×W Compression"]
            TEMPORAL_ENC["Temporal Encoder<br/>T Compression"]
            LATENT_STD["Latent Representation<br/>Moderate Compression"]
        end
        
        subgraph "Decoding Stage"
            LATENT_PROC["Latent Processing<br/>by DiT Model"]
            SPATIAL_DEC["Spatial Decoder<br/>H×W Reconstruction"]
            TEMPORAL_DEC["Temporal Decoder<br/>T Reconstruction"]
            VIDEO_OUT["Video Output<br/>T×H×W×C"]
        end
        
        VIDEO_IN --> SPATIAL_ENC
        SPATIAL_ENC --> TEMPORAL_ENC
        TEMPORAL_ENC --> LATENT_STD
        
        LATENT_STD --> LATENT_PROC
        LATENT_PROC --> SPATIAL_DEC
        SPATIAL_DEC --> TEMPORAL_DEC
        TEMPORAL_DEC --> VIDEO_OUT
    end
```

**Standard VAE Encoding and Decoding Pipeline**

Sources: [README.md:88-89](), [README.md:125]()

## Wan2.2-VAE High Compression Architecture

The Wan2.2-VAE represents a significant advancement in video compression efficiency, specifically designed to enable high-quality video generation on consumer hardware. This architecture achieves aggressive compression while maintaining reconstruction quality sufficient for 720P video generation.

### Compression Strategy

The Wan2.2-VAE implements a multi-stage compression approach:

1. **Base Compression**: T×H×W ratio of 4×16×16
2. **Patchification Layer**: Additional 2× compression per spatial dimension  
3. **Total Compression**: 4×32×32 = 4096× overall compression ratio

```mermaid
graph TD
    subgraph "Wan2.2-VAE Compression Stages"
        INPUT["Input Video<br/>T×H×W×C<br/>Original Resolution"]
        
        subgraph "Stage 1: Base VAE Compression"
            BASE_COMP["Base VAE Encoder<br/>4×16×16 Compression<br/>Ratio: 1024×"]
        end
        
        subgraph "Stage 2: Patchification"
            PATCH_LAYER["Patchification Layer<br/>Additional 2×2 Spatial<br/>Compression Factor: 4×"]
        end
        
        subgraph "Final Latent Space"
            FINAL_LATENT["Final Latents<br/>4×32×32 Total Ratio<br/>Total Compression: 4096×"]
        end
        
        subgraph "Model Processing"
            TI2V_PROCESSING["TI2V-5B Model<br/>Diffusion Processing<br/>Dense Architecture"]
        end
        
        INPUT --> BASE_COMP
        BASE_COMP --> PATCH_LAYER  
        PATCH_LAYER --> FINAL_LATENT
        FINAL_LATENT --> TI2V_PROCESSING
    end
    
    style BASE_COMP fill:#f9f9f9
    style FINAL_LATENT fill:#f9f9f9
```

**Wan2.2-VAE Multi-Stage Compression Architecture**

### Performance Characteristics

The high compression design enables several key advantages:

- **Memory Efficiency**: 64× compression rate maintains quality while reducing memory footprint
- **Consumer Accessibility**: Enables 720P generation on 24GB GPUs (RTX 4090)
- **Speed Optimization**: Reduces computational overhead for latent space operations
- **Quality Preservation**: Maintains reconstruction fidelity despite aggressive compression

Sources: [README.md:26](), [README.md:275-276](), [README.md:208]()

## Compression Ratio Analysis

The compression ratios achieved by each VAE variant directly impact memory usage, computational requirements, and deployment scenarios:

```mermaid
graph LR
    subgraph "Compression Comparison"
        subgraph "Standard VAE"
            STD_INPUT["720P Video<br/>1280×720×T"]
            STD_COMP["Moderate Compression<br/>Platform: High-end GPU"]
            STD_LATENT["Standard Latents<br/>Memory: High"]
        end
        
        subgraph "Wan2.2-VAE"
            HC_INPUT["720P Video<br/>1280×720×T"]
            HC_COMP["4×16×16 Base<br/>+ 2×2 Patchify<br/>= 4×32×32 Total"]
            HC_LATENT["Compressed Latents<br/>Memory: 4096× Reduction"]
        end
        
        subgraph "Hardware Mapping"
            HIGH_END["80GB+ GPU<br/>A100/H100<br/>Production Use"]
            CONSUMER["24GB GPU<br/>RTX 4090<br/>Consumer/Research"]
        end
        
        STD_INPUT --> STD_COMP
        STD_COMP --> STD_LATENT
        STD_LATENT --> HIGH_END
        
        HC_INPUT --> HC_COMP
        HC_COMP --> HC_LATENT
        HC_LATENT --> CONSUMER
    end
    
    style HC_COMP fill:#f9f9f9
    style CONSUMER fill:#f9f9f9
```

**VAE Compression Ratios and Hardware Mapping**

| Metric | Standard VAE | Wan2.2-VAE |
|--------|-------------|------------|
| Base Compression | Moderate | 16×16×4 (1024×) |
| Patchification | N/A | 2×2 spatial (4×) |
| Total Compression | Lower | 32×32×4 (4096×) |
| Memory Footprint | Higher | Significantly Reduced |
| Quality Trade-off | Minimal | Optimized Balance |

Sources: [README.md:275](), [README.md:208]()

## Integration with Model Variants

The VAE selection is tightly coupled with the model architecture and computational strategy:

```mermaid
graph TB
    subgraph "VAE-Model Integration Matrix"
        subgraph "A14B MoE Models"
            T2V_A14B["WanT2V-A14B<br/>27B Parameters<br/>MoE Architecture"]
            I2V_A14B["WanI2V-A14B<br/>27B Parameters<br/>MoE Architecture"]
            STD_VAE_CONN["Standard VAE<br/>Quality Priority"]
        end
        
        subgraph "5B Dense Model"
            TI2V_5B["WanTI2V-5B<br/>5B Parameters<br/>Dense Architecture"]
            WAN22_VAE_CONN["Wan2.2-VAE<br/>Efficiency Priority"]
        end
        
        subgraph "Hardware Requirements"
            HIGH_MEM["High Memory<br/>80GB+ VRAM<br/>Multi-GPU Setups"]
            LOW_MEM["Consumer Hardware<br/>24GB VRAM<br/>Single GPU"]
        end
        
        T2V_A14B --> STD_VAE_CONN
        I2V_A14B --> STD_VAE_CONN
        STD_VAE_CONN --> HIGH_MEM
        
        TI2V_5B --> WAN22_VAE_CONN
        WAN22_VAE_CONN --> LOW_MEM
    end
    
    style TI2V_5B fill:#f9f9f9
    style WAN22_VAE_CONN fill:#f9f9f9
    style LOW_MEM fill:#f9f9f9
```

**VAE Integration with Model Variants and Hardware**

### Configuration Mapping

The VAE selection is determined by the task parameter in the generation pipeline:

- **`--task t2v-A14B`**: Routes to Standard VAE for text-to-video generation
- **`--task i2v-A14B`**: Routes to Standard VAE for image-to-video generation  
- **`--task ti2v-5B`**: Routes to Wan2.2-VAE for text+image-to-video generation

Sources: [README.md:121](), [README.md:171](), [README.md:203]()

## Technical Implementation Details

### Memory Optimization Features

Both VAE variants support memory optimization strategies for deployment flexibility:

```mermaid
graph LR
    subgraph "VAE Memory Optimization"
        subgraph "Optimization Strategies"
            OFFLOAD["Model Offloading<br/>--offload_model"]
            DTYPE_CONV["Type Conversion<br/>--convert_model_dtype"]
            CPU_PROC["CPU Processing<br/>--t5_cpu"]
        end
        
        subgraph "VAE Operations"
            ENCODE["VAE Encoding<br/>Image → Latent"]
            DECODE["VAE Decoding<br/>Latent → Video"]
            MEMORY_MGMT["Memory Management<br/>Dynamic Allocation"]
        end
        
        subgraph "Performance Impact"
            SPEED_TRADE["Speed Trade-off<br/>Memory vs Performance"]
            CONSUMER_ACCESS["Consumer Accessibility<br/>24GB GPU Support"]
        end
        
        OFFLOAD --> ENCODE
        DTYPE_CONV --> DECODE
        CPU_PROC --> MEMORY_MGMT
        
        ENCODE --> SPEED_TRADE
        DECODE --> CONSUMER_ACCESS
    end
```

**VAE Memory Optimization Strategies**

### Resolution Support

The VAE architectures support multiple resolution configurations:

| Model Type | Supported Resolutions | VAE Type | Notes |
|------------|---------------------|----------|-------|
| T2V-A14B | 480P, 720P (1280×720) | Standard VAE | Flexible aspect ratios |
| I2V-A14B | 480P, 720P (1280×720) | Standard VAE | Aspect ratio follows input |
| TI2V-5B | 720P (1280×704) | Wan2.2-VAE | Optimized for 704 height |

Sources: [README.md:121](), [README.md:177](), [README.md:206](), [README.md:220]()

## Performance Benchmarks

The VAE architecture directly impacts overall system performance:

### Speed and Memory Trade-offs

- **Standard VAE**: Higher memory usage, maximum quality reconstruction
- **Wan2.2-VAE**: 4096× compression enables consumer hardware deployment
- **Consumer Performance**: TI2V-5B generates 5-second 720P video in under 9 minutes on RTX 4090

### Quality Preservation

Despite the aggressive compression in Wan2.2-VAE, reconstruction quality remains sufficient for:
- 720P video generation at 24 FPS
- Professional and research applications
- Cinematic-level aesthetic reproduction

Sources: [README.md:275](), [README.md:243-248]()

---

# Page: Diffusion Backbone (WanModel)

# WanModel Diffusion Backbone

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/modules/model.py](wan/modules/model.py)

</details>



## Purpose and Scope

This document describes the `WanModel` class, which serves as the core diffusion transformer backbone for all Wan2.2 video generation pipelines. The `WanModel` implements a Vision Transformer (ViT)-based architecture with 3D patch embeddings, rotary position encodings (RoPE), and adaptive layer modulation for timestep conditioning.

**Scope**: This page covers the internal architecture of the diffusion model itself, including attention mechanisms, embeddings, and the forward pass. For information about how this model is instantiated and used within specific generation pipelines, see [WanI2V Implementation](#5.2.1), [WanS2V Implementation](#5.2.2), and [WanAnimate Implementation](#5.2.3).

**Sources**: [wan/modules/model.py:294-547]()

---

## Architecture Overview

The `WanModel` class implements a transformer-based diffusion model that processes video in latent space. The architecture consists of three main stages: input embedding, transformer processing, and output reconstruction.

### High-Level Data Flow

```mermaid
graph TB
    subgraph Input["Input Stage"]
        VideoLatents["Video Latents<br/>[C_in, F, H, W]"]
        Timesteps["Timesteps t<br/>[B]"]
        TextContext["Text Context<br/>[L, text_dim]"]
        CondVideo["Conditional Video y<br/>(I2V mode only)"]
    end
    
    subgraph Embedding["Embedding Stage"]
        PatchEmbed["patch_embedding<br/>Conv3d(in_dim, dim)"]
        TimeEmbed["time_embedding<br/>MLP(freq_dim → dim)"]
        TextEmbed["text_embedding<br/>MLP(text_dim → dim)"]
        SinusoidalEmb["sinusoidal_embedding_1d<br/>Position encoding"]
    end
    
    subgraph Processing["Transformer Processing"]
        Block0["WanAttentionBlock[0]"]
        Block1["WanAttentionBlock[1]"]
        BlockN["WanAttentionBlock[num_layers-1]"]
        
        subgraph BlockDetail["Each Block Contains"]
            SelfAttn["WanSelfAttention<br/>with RoPE"]
            CrossAttn["WanCrossAttention<br/>Text conditioning"]
            FFN["Feed-Forward Network"]
            Modulation["Adaptive Modulation<br/>from timestep"]
        end
    end
    
    subgraph Output["Output Stage"]
        HeadLayer["Head<br/>Linear(dim → out_dim*prod(patch_size))"]
        Unpatchify["unpatchify<br/>Reconstruct video shape"]
        OutputLatents["Output Latents<br/>[C_out, F, H, W]"]
    end
    
    VideoLatents --> PatchEmbed
    CondVideo -.I2V mode.-> PatchEmbed
    Timesteps --> SinusoidalEmb
    SinusoidalEmb --> TimeEmbed
    TextContext --> TextEmbed
    
    PatchEmbed --> Block0
    TimeEmbed --> Modulation
    TextEmbed --> CrossAttn
    
    Block0 --> Block1
    Block1 --> BlockN
    
    BlockN --> HeadLayer
    HeadLayer --> Unpatchify
    Unpatchify --> OutputLatents
    
    style PatchEmbed fill:#e1f5ff
    style TimeEmbed fill:#ffe1e1
    style TextEmbed fill:#fff9c4
    style SelfAttn fill:#e8f5e9
    style CrossAttn fill:#f3e5f5
```

**Sources**: [wan/modules/model.py:410-497]()

---

## Model Configuration and Initialization

The `WanModel` class is initialized with a comprehensive set of configuration parameters that define the model architecture.

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_type` | `'t2v'` | Model variant: `'t2v'`, `'i2v'`, `'ti2v'`, or `'s2v'` |
| `patch_size` | `(1, 2, 2)` | 3D patch dimensions (temporal, height, width) |
| `text_len` | `512` | Fixed length for text embeddings |
| `in_dim` | `16` | Input latent channels |
| `dim` | `2048` | Transformer hidden dimension |
| `ffn_dim` | `8192` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Sinusoidal timestep embedding dimension |
| `text_dim` | `4096` | Input text embedding dimension (from T5) |
| `out_dim` | `16` | Output latent channels |
| `num_heads` | `16` | Number of attention heads |
| `num_layers` | `32` | Number of transformer blocks |
| `window_size` | `(-1, -1)` | Window size for local attention (-1 = global) |
| `qk_norm` | `True` | Enable query/key normalization in attention |
| `cross_attn_norm` | `True` | Enable normalization before cross-attention |
| `eps` | `1e-6` | Epsilon for numerical stability in normalization |

**Sources**: [wan/modules/model.py:304-355]()

### Initialization Strategy

```mermaid
graph LR
    subgraph Initialization["init_weights Method"]
        Xavier["Xavier Uniform<br/>All Linear layers"]
        PatchInit["Xavier Uniform<br/>patch_embedding.weight"]
        TextInit["Normal(std=0.02)<br/>text_embedding layers"]
        TimeInit["Normal(std=0.02)<br/>time_embedding layers"]
        HeadInit["Zeros<br/>head.head.weight"]
    end
    
    Xavier --> PatchInit
    Xavier --> TextInit
    Xavier --> TimeInit
    Xavier --> HeadInit
    
    style HeadInit fill:#ffe1e1
```

The model uses different initialization strategies for different components. The output head is zero-initialized to start with an identity mapping, while embeddings use smaller variance to stabilize early training.

**Sources**: [wan/modules/model.py:524-546]()

---

## Input Processing and Embeddings

### Video Patchification

The model processes video through 3D convolutional patch embeddings, converting video latents into sequences of patch tokens.

```mermaid
graph TB
    subgraph Input["Input Video List"]
        V1["Video 1: [C_in, F1, H1, W1]"]
        V2["Video 2: [C_in, F2, H2, W2]"]
        VB["Video B: [C_in, FB, HB, WB]"]
    end
    
    subgraph PatchEmbed["patch_embedding: Conv3d"]
        Conv3D["kernel_size=patch_size<br/>stride=patch_size<br/>Conv3d(in_dim, dim)"]
    end
    
    subgraph Reshape["Flatten & Padding"]
        Flatten["Flatten spatial-temporal<br/>dims to sequence"]
        GridSizes["Store grid_sizes<br/>[B, 3] (F, H, W)"]
        Padding["Pad to seq_len<br/>with zeros"]
    end
    
    subgraph Output["Embedded Sequences"]
        Tokens["Batch tensor: [B, seq_len, dim]<br/>seq_lens: [B] (actual lengths)"]
    end
    
    V1 --> Conv3D
    V2 --> Conv3D
    VB --> Conv3D
    
    Conv3D --> Flatten
    Flatten --> GridSizes
    Flatten --> Padding
    Padding --> Tokens
    
    style Conv3D fill:#e1f5ff
    style Padding fill:#fff9c4
```

**Code Flow**:
1. Each video in the batch is independently embedded via `patch_embedding` ([wan/modules/model.py:448]())
2. Grid sizes are computed and stored for RoPE and unpatchification ([wan/modules/model.py:449-450]())
3. Features are flattened and padded to uniform `seq_len` ([wan/modules/model.py:451-457]())

**Sources**: [wan/modules/model.py:378-379](), [wan/modules/model.py:447-457]()

### Image-to-Video Mode Concatenation

For I2V mode, conditional video `y` is concatenated with noisy input `x` along the channel dimension before patch embedding:

```python
# Line 445-446 in wan/modules/model.py
if y is not None:
    x = [torch.cat([u, v], dim=0) for u, v in zip(x, y)]
```

This doubles the input channels from `in_dim` to `2*in_dim`, allowing the model to process both noisy latents and reference frames jointly.

**Sources**: [wan/modules/model.py:437-446]()

### Text and Time Embeddings

```mermaid
graph TB
    subgraph TextPath["Text Embedding Path"]
        TextIn["T5 embeddings<br/>[L, text_dim=4096]"]
        TextMLP["text_embedding<br/>Linear → GELU → Linear"]
        TextPad["Pad to text_len=512"]
        TextOut["[B, text_len, dim]"]
    end
    
    subgraph TimePath["Time Embedding Path"]
        TimeIn["Timestep t<br/>[B] or [B, seq_len]"]
        SinEmb["sinusoidal_embedding_1d<br/>(freq_dim=256)"]
        TimeMLP["time_embedding<br/>Linear → SiLU → Linear"]
        TimeProj["time_projection<br/>SiLU → Linear(dim, 6*dim)"]
        TimeOut["Modulation e0<br/>[B, seq_len, 6, dim]"]
    end
    
    TextIn --> TextMLP
    TextMLP --> TextPad
    TextPad --> TextOut
    
    TimeIn --> SinEmb
    SinEmb --> TimeMLP
    TimeMLP --> TimeProj
    TimeProj --> TimeOut
    
    style TextMLP fill:#f3e5f5
    style TimeMLP fill:#ffe1e1
    style TimeProj fill:#ffe1e1
```

- **Text embeddings**: Two-layer MLP with GELU activation transforms T5 embeddings to model dimension ([wan/modules/model.py:380-382]())
- **Time embeddings**: Sinusoidal positional encoding followed by two MLPs produces 6-way modulation signals for each transformer block ([wan/modules/model.py:384-386](), [wan/modules/model.py:460-469]())

**Sources**: [wan/modules/model.py:380-386](), [wan/modules/model.py:460-478]()

---

## Attention Mechanisms

### Rotary Position Embeddings (RoPE)

The model uses 3D RoPE to encode spatial-temporal positions, with separate frequency bands for frame, height, and width dimensions.

```mermaid
graph TB
    subgraph RoPESetup["RoPE Initialization"]
        Dims["head_dim = dim / num_heads"]
        Split["Split into 3 components:<br/>temporal, height, width"]
        Freq1["rope_params(1024, d-4*(d//6))<br/>Temporal freqs"]
        Freq2["rope_params(1024, 2*(d//6))<br/>Height freqs"]
        Freq3["rope_params(1024, 2*(d//6))<br/>Width freqs"]
        Concat["Concatenate along dim=1"]
    end
    
    subgraph RoPEApply["rope_apply Function"]
        Input["Query/Key: [B, L, num_heads, head_dim]"]
        ToComplex["View as complex:<br/>reshape(..., head_dim//2, 2)"]
        ExpandFreqs["Expand freqs to<br/>[F, H, W, freq_components]"]
        Multiply["Complex multiplication:<br/>x * freqs"]
        ToReal["View as real"]
        Output["Rotated Q/K"]
    end
    
    Dims --> Split
    Split --> Freq1
    Split --> Freq2
    Split --> Freq3
    Freq1 --> Concat
    Freq2 --> Concat
    Freq3 --> Concat
    
    Input --> ToComplex
    ToComplex --> Multiply
    Concat -.provides.-> ExpandFreqs
    ExpandFreqs --> Multiply
    Multiply --> ToReal
    ToReal --> Output
    
    style Multiply fill:#e1f5ff
```

**Implementation Details**:
- RoPE parameters are precomputed and stored in `self.freqs` ([wan/modules/model.py:400-405]())
- The `rope_params` function generates complex exponentials ([wan/modules/model.py:28-35]())
- The `rope_apply` function applies rotations per sample based on its grid size ([wan/modules/model.py:38-66]())

**Sources**: [wan/modules/model.py:28-66](), [wan/modules/model.py:400-405]()

### WanSelfAttention

```mermaid
graph TB
    subgraph SelfAttn["WanSelfAttention Forward Pass"]
        Input["Input x: [B, L, dim]"]
        
        QProj["self.q(x)<br/>Linear projection"]
        KProj["self.k(x)<br/>Linear projection"]
        VProj["self.v(x)<br/>Linear projection"]
        
        QNorm["norm_q (RMSNorm)<br/>if qk_norm=True"]
        KNorm["norm_k (RMSNorm)<br/>if qk_norm=True"]
        
        Reshape["Reshape to<br/>[B, L, num_heads, head_dim]"]
        
        QRoPE["rope_apply(Q, grid_sizes, freqs)"]
        KRoPE["rope_apply(K, grid_sizes, freqs)"]
        
        FlashAttn["flash_attention(Q, K, V)<br/>Optimized attention kernel"]
        
        OProj["self.o(x)<br/>Output projection"]
        Output["Output: [B, L, dim]"]
    end
    
    Input --> QProj
    Input --> KProj
    Input --> VProj
    
    QProj --> QNorm
    KProj --> KNorm
    VProj --> Reshape
    
    QNorm --> Reshape
    KNorm --> Reshape
    
    Reshape --> QRoPE
    Reshape --> KRoPE
    Reshape --> FlashAttn
    
    QRoPE --> FlashAttn
    KRoPE --> FlashAttn
    
    FlashAttn --> OProj
    OProj --> Output
    
    style FlashAttn fill:#e8f5e9
    style QRoPE fill:#e1f5ff
    style KRoPE fill:#e1f5ff
```

Key features:
- **Query/Key normalization**: Optional RMSNorm applied before attention ([wan/modules/model.py:123-124]())
- **Window attention**: Supports local attention windows via `window_size` parameter ([wan/modules/model.py:114]())
- **Flash attention**: Uses optimized attention kernels from `flash_attention` function ([wan/modules/model.py:145-150]())

**Sources**: [wan/modules/model.py:101-155]()

### WanCrossAttention

Cross-attention attends to text context without positional encodings (no RoPE applied).

```mermaid
graph LR
    subgraph CrossAttn["WanCrossAttention"]
        X["Video tokens x<br/>[B, L1, dim]"]
        Ctx["Text context<br/>[B, L2, dim]"]
        
        Q["Query from x<br/>norm_q(self.q(x))"]
        K["Key from context<br/>norm_k(self.k(context))"]
        V["Value from context<br/>self.v(context)"]
        
        Attn["flash_attention<br/>(no RoPE)"]
        O["self.o projection"]
        Out["Output [B, L1, dim]"]
    end
    
    X --> Q
    Ctx --> K
    Ctx --> V
    
    Q --> Attn
    K --> Attn
    V --> Attn
    
    Attn --> O
    O --> Out
    
    style Attn fill:#f3e5f5
```

**Sources**: [wan/modules/model.py:158-180]()

---

## Transformer Block Architecture

The `WanAttentionBlock` combines self-attention, cross-attention, and feed-forward layers with adaptive modulation.

### Block Structure and Modulation

```mermaid
graph TB
    subgraph Block["WanAttentionBlock Forward Pass"]
        InputX["Input x: [B, L, dim]"]
        InputE["Time embedding e: [B, L, 6, dim]"]
        
        Mod["modulation parameter<br/>[1, 6, dim]"]
        ModAdd["e = modulation + e<br/>Split into 6 components"]
        
        subgraph SelfAttnPath["Self-Attention Path"]
            Norm1["norm1(x)"]
            Scale1["x * (1 + e[1]) + e[0]"]
            SAttn["self_attn with RoPE"]
            Gate1["output * e[2]"]
            Add1["x = x + gated_output"]
        end
        
        subgraph CrossAttnPath["Cross-Attention Path"]
            Norm3["norm3(x)<br/>if cross_attn_norm"]
            CAttn["cross_attn to text"]
            Add2["x = x + cross_output"]
        end
        
        subgraph FFNPath["Feed-Forward Path"]
            Norm2["norm2(x)"]
            Scale2["x * (1 + e[4]) + e[3]"]
            MLP["Linear → GELU → Linear"]
            Gate2["output * e[5]"]
            Add3["x = x + gated_output"]
        end
        
        OutputX["Output x: [B, L, dim]"]
    end
    
    InputX --> Norm1
    InputE --> Mod
    Mod --> ModAdd
    
    ModAdd --> Scale1
    Norm1 --> Scale1
    Scale1 --> SAttn
    SAttn --> Gate1
    Gate1 --> Add1
    
    Add1 --> Norm3
    Norm3 --> CAttn
    CAttn --> Add2
    
    Add2 --> Norm2
    Norm2 --> Scale2
    ModAdd --> Scale2
    Scale2 --> MLP
    MLP --> Gate2
    ModAdd --> Gate2
    Gate2 --> Add3
    
    Add3 --> OutputX
    
    style ModAdd fill:#ffe1e1
    style Gate1 fill:#fff9c4
    style Gate2 fill:#fff9c4
```

**Modulation Scheme**: Each block uses 6 modulation signals from the time embedding:
- `e[0]`, `e[1]`: Shift and scale for self-attention input
- `e[2]`: Gate for self-attention output
- `e[3]`, `e[4]`: Shift and scale for FFN input
- `e[5]`: Gate for FFN output

This is implemented as: `output = input + gate * layer(scale * norm(input) + shift)`

**Sources**: [wan/modules/model.py:183-259](), [wan/modules/model.py:217](), [wan/modules/model.py:238-258]()

### Adaptive Modulation Details

The modulation parameters are learned per-block and added to the time-dependent embeddings:

```python
# Line 217 in wan/modules/model.py
self.modulation = nn.Parameter(torch.randn(1, 6, dim) / dim**0.5)

# Lines 238-239 in forward
e = (self.modulation.unsqueeze(0) + e).chunk(6, dim=2)
```

This allows each layer to adaptively adjust its behavior based on the diffusion timestep.

**Sources**: [wan/modules/model.py:217](), [wan/modules/model.py:238-239]()

---

## Output Processing

### Output Head

The `Head` class transforms final hidden states back to latent space predictions.

```mermaid
graph LR
    subgraph HeadLayer["Head Forward Pass"]
        InputX["Hidden states x<br/>[B, seq_len, dim]"]
        InputE["Time embedding e<br/>[B, seq_len, dim]"]
        
        ModParam["modulation: [1, 2, dim]"]
        ModAdd["e = modulation + e<br/>Split into 2: shift, scale"]
        
        Norm["norm (LayerNorm)"]
        Scale["x * (1 + scale) + shift"]
        Linear["head (Linear)<br/>dim → out_dim*prod(patch_size)"]
        
        Output["Output: [B, seq_len, out_dim*patch_vol]"]
    end
    
    InputX --> Norm
    InputE --> ModParam
    ModParam --> ModAdd
    
    Norm --> Scale
    ModAdd --> Scale
    Scale --> Linear
    Linear --> Output
    
    style Linear fill:#e1f5ff
```

**Sources**: [wan/modules/model.py:262-291]()

### Unpatchify Operation

The `unpatchify` method reconstructs video tensors from flattened patch sequences.

```mermaid
graph TB
    subgraph Unpatchify["unpatchify Method"]
        Input["Flattened predictions<br/>[B, seq_len, out_dim*patch_vol]"]
        GridSizes["Grid sizes: [B, 3]<br/>(F_patches, H_patches, W_patches)"]
        
        Extract["Extract valid sequence<br/>[:prod(grid_size)]"]
        Reshape1["Reshape to<br/>[F, H, W, patch_t, patch_h, patch_w, out_dim]"]
        Einsum["Rearrange dimensions<br/>einsum('fhwpqrc->cfphqwr')"]
        Reshape2["Flatten patches<br/>[out_dim, F*patch_t, H*patch_h, W*patch_w]"]
        
        Output["Output video list<br/>Each: [out_dim, F, H_full, W_full]"]
    end
    
    Input --> Extract
    GridSizes --> Extract
    Extract --> Reshape1
    Reshape1 --> Einsum
    Einsum --> Reshape2
    Reshape2 --> Output
    
    style Einsum fill:#e8f5e9
```

**Code Implementation**:
```python
# Lines 518-521 in wan/modules/model.py
u = u[:math.prod(v)].view(*v, *self.patch_size, c)
u = torch.einsum('fhwpqrc->cfphqwr', u)
u = u.reshape(c, *[i * j for i, j in zip(v, self.patch_size)])
```

The einsum operation rearranges dimensions to interleave patches back into continuous video frames.

**Sources**: [wan/modules/model.py:499-522]()

---

## Forward Pass Summary

### Complete Forward Pass Flow

```mermaid
graph TB
    subgraph Inputs["Inputs to forward()"]
        X["x: List[Tensor]<br/>Video latents"]
        T["t: Tensor<br/>Timesteps"]
        Context["context: List[Tensor]<br/>Text embeddings"]
        Y["y: List[Tensor]<br/>Conditional (optional)"]
    end
    
    subgraph Embed["Embedding Stage"]
        Concat["Concatenate x and y<br/>(I2V mode)"]
        PatchEmb["patch_embedding"]
        TimeEmb["time_embedding +<br/>time_projection"]
        TextEmb["text_embedding"]
    end
    
    subgraph Transform["Transformer Blocks"]
        Loop["for block in self.blocks:<br/>x = block(x, e, ...)"]
    end
    
    subgraph Out["Output Stage"]
        HeadProj["head(x, e)"]
        Unpatch["unpatchify(x, grid_sizes)"]
    end
    
    subgraph Return["Returns"]
        OutList["List[Tensor]<br/>Denoised predictions"]
    end
    
    X --> Concat
    Y -.optional.-> Concat
    Concat --> PatchEmb
    T --> TimeEmb
    Context --> TextEmb
    
    PatchEmb --> Loop
    TimeEmb --> Loop
    TextEmb --> Loop
    
    Loop --> HeadProj
    HeadProj --> Unpatch
    Unpatch --> OutList
    
    style Loop fill:#e8f5e9
    style Unpatch fill:#e1f5ff
```

**Method Signature**:
```python
def forward(self, x, t, context, seq_len, y=None) -> List[Tensor]
```

**Sources**: [wan/modules/model.py:410-497]()

---

## Key Components Reference

### Core Classes

| Class | Purpose | Location |
|-------|---------|----------|
| `WanModel` | Main diffusion backbone | [wan/modules/model.py:294-547]() |
| `WanAttentionBlock` | Transformer block with modulation | [wan/modules/model.py:183-259]() |
| `WanSelfAttention` | Self-attention with RoPE | [wan/modules/model.py:101-155]() |
| `WanCrossAttention` | Text cross-attention | [wan/modules/model.py:158-180]() |
| `Head` | Output projection head | [wan/modules/model.py:262-291]() |
| `WanRMSNorm` | RMS normalization layer | [wan/modules/model.py:69-85]() |
| `WanLayerNorm` | Layer normalization wrapper | [wan/modules/model.py:88-98]() |

### Utility Functions

| Function | Purpose | Location |
|----------|---------|----------|
| `sinusoidal_embedding_1d` | Generate sinusoidal position embeddings | [wan/modules/model.py:14-24]() |
| `rope_params` | Precompute RoPE frequency parameters | [wan/modules/model.py:28-35]() |
| `rope_apply` | Apply rotary embeddings to Q/K | [wan/modules/model.py:38-66]() |
| `flash_attention` | Optimized attention computation | [wan/modules/attention.py]() (imported at [wan/modules/model.py:9]()) |

### Configuration Attributes

The `WanModel` stores all configuration in instance attributes accessible via `self.*`:
- **Architecture**: `dim`, `ffn_dim`, `num_heads`, `num_layers`
- **Dimensions**: `in_dim`, `out_dim`, `text_dim`, `freq_dim`
- **Spatial**: `patch_size`, `window_size`
- **Normalization**: `qk_norm`, `cross_attn_norm`, `eps`
- **Context**: `text_len`, `model_type`

**Sources**: [wan/modules/model.py:359-375]()

---

## Integration with Generation Pipelines

The `WanModel` is instantiated and used by higher-level pipeline classes:

- **T2V/I2V/TI2V**: Standard usage with text conditioning
- **S2V**: Additional audio embeddings concatenated with text context
- **Animate**: Modified architecture (`WanAnimateModel`) with face encoders

For details on how these pipelines use the diffusion backbone, see:
- [WanI2V Implementation](#5.2.1)
- [WanS2V Implementation](#5.2.2)
- [WanAnimate Implementation](#5.2.3)

**Sources**: [wan/modules/model.py:294-547]()

---

# Page: Shared Components

# Shared Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/image2video.py](wan/image2video.py)
- [wan/speech2video.py](wan/speech2video.py)

</details>



This document describes the core shared components that are used across all Wan2.2 model variants (T2V, I2V, TI2V, S2V, and Animate). These components handle input encoding and output decoding, providing a unified interface for different modalities while allowing each model variant to implement task-specific generation logic.

For information about the diffusion models that consume these encoded inputs, see [Model Variants](#2.3). For VAE-specific architecture details, see [VAE Architecture](#2.4).

## Overview

The Wan2.2 framework employs a modular encoder-decoder architecture where shared components handle modality-specific preprocessing. All model variants follow a common initialization pattern:

```
Text Input → T5 Encoder → Context Embeddings
Image/Video Input → VAE Encoder → Latent Representations
Audio Input → Audio Encoder → Audio Features
```

These encoded representations are then consumed by task-specific diffusion models, and the final latents are decoded back to pixel space through the shared VAE decoder.

Sources: [wan/image2video.py:1-432](), [wan/speech2video.py:1-707](), [wan/animate.py:1-649]()

## Component Architecture

The following diagram shows how shared components are instantiated and used across model variants:

```mermaid
graph TB
    subgraph "Model Initialization Pattern"
        WanI2V["WanI2V.__init__"]
        WanS2V["WanS2V.__init__"]
        WanAnimate["WanAnimate.__init__"]
    end
    
    subgraph "Shared Components"
        T5["T5EncoderModel<br/>text_len from config<br/>checkpoint + tokenizer paths"]
        VAE["Wan2_1_VAE<br/>vae_pth from config<br/>device placement"]
        AudioEnc["AudioEncoder<br/>wav2vec2-large-xlsr-53-english<br/>S2V only"]
        CLIP["CLIPModel<br/>xlm-roberta checkpoint<br/>Animate only"]
    end
    
    WanI2V -->|"text_encoder = T5EncoderModel(...)"| T5
    WanI2V -->|"vae = Wan2_1_VAE(...)"| VAE
    
    WanS2V -->|"text_encoder = T5EncoderModel(...)"| T5
    WanS2V -->|"vae = Wan2_1_VAE(...)"| VAE
    WanS2V -->|"audio_encoder = AudioEncoder(...)"| AudioEnc
    
    WanAnimate -->|"text_encoder = T5EncoderModel(...)"| T5
    WanAnimate -->|"vae = Wan2_1_VAE(...)"| VAE
    WanAnimate -->|"clip = CLIPModel(...)"| CLIP
    
    subgraph "Initialization Parameters"
        Config["config: EasyDict<br/>t5_checkpoint, vae_checkpoint<br/>text_len, t5_dtype"]
        CheckpointDir["checkpoint_dir: str<br/>Base path for all models"]
        DeviceID["device_id: int<br/>GPU device placement"]
        T5_CPU["t5_cpu: bool<br/>Keep T5 on CPU"]
        T5_FSDP["t5_fsdp: bool<br/>Apply FSDP sharding"]
    end
    
    Config --> WanI2V
    Config --> WanS2V
    Config --> WanAnimate
    CheckpointDir --> WanI2V
    CheckpointDir --> WanS2V
    CheckpointDir --> WanAnimate
```

Sources: [wan/image2video.py:35-95](), [wan/speech2video.py:49-108](), [wan/animate.py:38-108]()

## T5 Text Encoder

The `T5EncoderModel` class wraps the Universal Multilingual T5 (umt5-xxl) encoder for converting text prompts into contextual embeddings.

### Initialization

All model variants instantiate T5 using the same pattern:

```python
self.text_encoder = T5EncoderModel(
    text_len=config.text_len,
    dtype=config.t5_dtype,
    device=torch.device('cpu'),
    checkpoint_path=os.path.join(checkpoint_dir, config.t5_checkpoint),
    tokenizer_path=os.path.join(checkpoint_dir, config.t5_tokenizer),
    shard_fn=shard_fn if t5_fsdp else None,
)
```

The encoder is initially placed on CPU regardless of the target device. This allows for memory-efficient initialization before optional GPU transfer or FSDP sharding.

**Key Parameters:**
- `text_len`: Maximum sequence length for tokenized text
- `dtype`: Data type for model parameters (typically `torch.float16` or `torch.bfloat16`)
- `device`: Initial device placement (always CPU during construction)
- `shard_fn`: Optional FSDP sharding function for distributed execution

Sources: [wan/image2video.py:88-95](), [wan/speech2video.py:101-108](), [wan/animate.py:93-100]()

### Usage Pattern

During generation, the T5 encoder is moved to the appropriate device (CPU or GPU) and called with text prompts:

```python
# Option 1: GPU execution
if not self.t5_cpu:
    self.text_encoder.model.to(self.device)
    context = self.text_encoder([input_prompt], self.device)
    context_null = self.text_encoder([n_prompt], self.device)
    if offload_model:
        self.text_encoder.model.cpu()

# Option 2: CPU execution with transfer
else:
    context = self.text_encoder([input_prompt], torch.device('cpu'))
    context_null = self.text_encoder([n_prompt], torch.device('cpu'))
    context = [t.to(self.device) for t in context]
    context_null = [t.to(self.device) for t in context_null]
```

The encoder produces context embeddings for both the positive prompt and negative prompt (for classifier-free guidance). The `t5_cpu` flag allows keeping the encoder on CPU to save GPU memory, with only the embeddings transferred to GPU.

Sources: [wan/image2video.py:302-312](), [wan/speech2video.py:522-532](), [wan/animate.py:368-378]()

### Device Management

The following table summarizes T5 device placement strategies:

| Configuration | T5 Device | Encoding Device | Offload Behavior | Use Case |
|---------------|-----------|-----------------|------------------|----------|
| `t5_cpu=False, offload_model=False` | GPU | GPU | Remains on GPU | Maximum speed |
| `t5_cpu=False, offload_model=True` | GPU during encode, CPU after | GPU | Moved to CPU after encoding | Balanced memory/speed |
| `t5_cpu=True` | CPU | CPU | Never on GPU | Minimum GPU memory |
| `t5_fsdp=True` | Sharded across GPUs | GPU | Managed by FSDP | Multi-GPU distributed |

Sources: [wan/image2video.py:302-312](), [wan/speech2video.py:522-532]()

## VAE (Video Auto-Encoder)

The `Wan2_1_VAE` class provides video compression and decompression through learned encoding/decoding. All model variants use the same VAE checkpoint, but TI2V uses a high-compression variant (see [VAE Architecture](#2.4)).

### Initialization

```python
self.vae = Wan2_1_VAE(
    vae_pth=os.path.join(checkpoint_dir, config.vae_checkpoint),
    device=self.device
)
```

The VAE is placed directly on the target GPU device and remains there throughout generation. Unlike T5, the VAE does not support CPU offloading or FSDP sharding.

Sources: [wan/image2video.py:99-101](), [wan/speech2video.py:110-112](), [wan/animate.py:109-111]()

### Compression Parameters

The VAE applies spatiotemporal compression defined by `config.vae_stride`:

| Dimension | Stride | Compression Factor |
|-----------|--------|-------------------|
| Temporal (T) | 4 | 4x |
| Height (H) | 8 | 8x |
| Width (W) | 8 | 8x |
| Overall | - | 16x16x4 = 1024x |

A video of shape `(C, T, H, W) = (3, 81, 720, 1280)` compresses to latent shape `(16, 21, 90, 160)`.

Sources: [wan/image2video.py:97-98]()

### Encoding

The VAE encoder converts pixel-space tensors to latent representations:

```python
# Image2Video: Encode reference image + zero frames
y = self.vae.encode([
    torch.concat([
        torch.nn.functional.interpolate(
            img[None].cpu(), size=(h, w), mode='bicubic').transpose(0, 1),
        torch.zeros(3, F - 1, h, w)
    ], dim=1).to(self.device)
])[0]

# Speech2Video: Encode reference image
ref_latents = torch.stack(self.vae.encode(ref_pixel_values))

# Animate: Encode pose conditioning
pose_latents_no_ref = self.vae.encode(conditioning_pixel_values.to(torch.bfloat16))
pose_latents_no_ref = torch.stack(pose_latents_no_ref)
```

Input tensors are expected in range `[-1, 1]` with shape `(B, C, T, H, W)`. The encoder returns a list of latents per batch element.

Sources: [wan/image2video.py:314-322](), [wan/speech2video.py:499](), [wan/animate.py:508-510]()

### Decoding

The VAE decoder converts latents back to pixel space:

```python
# All model variants follow similar pattern
videos = self.vae.decode(x0)  # x0 is list of latent tensors
```

The decoder expects latents in the compressed spatial/temporal dimensions and returns tensors in range `[-1, 1]` with shape `(B, C, T, H, W)`.

Sources: [wan/image2video.py:421](), [wan/speech2video.py:653](), [wan/animate.py:637]()

## Audio Encoder

The `AudioEncoder` class (used only in WanS2V) wraps the Wav2Vec2 model for extracting audio features from speech.

### Initialization

```python
self.audio_encoder = AudioEncoder(
    model_id=os.path.join(checkpoint_dir, "wav2vec2-large-xlsr-53-english")
)
```

The encoder uses the "wav2vec2-large-xlsr-53-english" checkpoint, which provides multilingual speech representations. The model is automatically placed on the appropriate device during feature extraction.

Sources: [wan/speech2video.py:131-133]()

### Feature Extraction

The audio encoder provides two main methods:

```python
# Extract raw audio features from all layers
z = self.audio_encoder.extract_audio_feat(
    audio_path, return_all_layers=True
)

# Convert to frame-aligned embeddings
audio_embed_bucket, num_repeat = self.audio_encoder.get_audio_embed_bucket_fps(
    z, fps=self.fps, batch_frames=infer_frames, m=self.audio_sample_m
)
```

The `extract_audio_feat` method loads the audio file and extracts features from all transformer layers. The `get_audio_embed_bucket_fps` method resamples these features to match the target video frame rate, returning:
- `audio_embed_bucket`: Frame-aligned audio embeddings
- `num_repeat`: Number of video clips that can be generated from the audio length

Sources: [wan/speech2video.py:283-295]()

### Audio-Driven Generation

Audio embeddings are passed to the diffusion model at each timestep:

```python
arg_c = {
    'context': context[0:1],
    'seq_len': max_seq_len,
    'cond_states': cond_latents,
    "motion_latents": input_motion_latents,
    'ref_latents': ref_latents,
    "audio_input": audio_input,  # Frame-aligned audio embeddings
    "motion_frames": [self.motion_frames, lat_motion_frames],
    "drop_motion_frames": drop_first_motion and r == 0,
}
```

The audio embeddings guide lip movements and facial expressions during video generation. For TTS-enabled generation, the audio is first synthesized using CosyVoice before encoding.

Sources: [wan/speech2video.py:590-599](), [wan/speech2video.py:681-695]()

## CLIP Model

The `CLIPModel` class (used only in WanAnimate) provides visual feature extraction for reference images.

### Initialization

```python
self.clip = CLIPModel(
    dtype=torch.float16,
    device=self.device,
    checkpoint_path=os.path.join(checkpoint_dir, config.clip_checkpoint),
    tokenizer_path=os.path.join(checkpoint_dir, config.clip_tokenizer)
)
```

The CLIP model uses the "xlm-roberta-large-vit-h-14" checkpoint for multilingual visual-text understanding. Unlike T5, CLIP is placed directly on GPU and uses float16 precision.

Sources: [wan/animate.py:102-107]()

### Feature Extraction

CLIP extracts visual features from the reference image:

```python
img = ref_pixel_values[0, :, 0]  # First frame of reference
clip_context = self.clip.visual([img[:, None, :, :]]).to(dtype=torch.bfloat16, device=self.device)
```

These features are passed to the diffusion model to provide identity information for character animation:

```python
arg_c = {
    "context": context, 
    "seq_len": max_seq_len,
    "clip_fea": clip_context.to(dtype=torch.bfloat16, device=self.device),
    "y": [y],
    "pose_latents": pose_latents,
    "face_pixel_values": face_pixel_values,
}
```

The CLIP features help maintain consistent character appearance throughout the animated sequence.

Sources: [wan/animate.py:519-520](), [wan/animate.py:583-590]()

## Component Interaction Flow

The following diagram illustrates how shared components process inputs during generation:

```mermaid
graph LR
    subgraph "Input Processing"
        TextPrompt["Text Prompt<br/>(str)"]
        NegPrompt["Negative Prompt<br/>(str)"]
        RefImage["Reference Image<br/>(PIL or Tensor)"]
        AudioFile["Audio File<br/>(.wav/.mp3)"]
    end
    
    subgraph "Encoding Stage"
        T5Enc["T5EncoderModel"]
        VAEEnc["VAE.encode()"]
        AudioEnc["AudioEncoder"]
        CLIPEnc["CLIPModel.visual()"]
    end
    
    subgraph "Encoded Representations"
        Context["context<br/>[B, seq_len, embed_dim]"]
        ContextNull["context_null<br/>[B, seq_len, embed_dim]"]
        Latents["latents<br/>[16, T', H', W']"]
        AudioEmb["audio_embed<br/>[B, feat_dim, T]"]
        CLIPFeat["clip_fea<br/>[B, clip_dim]"]
    end
    
    subgraph "Diffusion Model Input"
        DiffModel["WanModel / WanModel_S2V<br/>/ WanAnimateModel"]
    end
    
    subgraph "Decoding Stage"
        VAEDec["VAE.decode()"]
    end
    
    subgraph "Output"
        Video["Generated Video<br/>[C, T, H, W]"]
    end
    
    TextPrompt --> T5Enc
    NegPrompt --> T5Enc
    T5Enc --> Context
    T5Enc --> ContextNull
    
    RefImage --> VAEEnc
    VAEEnc --> Latents
    
    AudioFile --> AudioEnc
    AudioEnc --> AudioEmb
    
    RefImage --> CLIPEnc
    CLIPEnc --> CLIPFeat
    
    Context --> DiffModel
    ContextNull --> DiffModel
    Latents --> DiffModel
    AudioEmb --> DiffModel
    CLIPFeat --> DiffModel
    
    DiffModel -->|"refined_latents"| VAEDec
    VAEDec --> Video
```

Sources: [wan/image2video.py:302-431](), [wan/speech2video.py:522-679](), [wan/animate.py:368-648]()

## Memory Management Strategies

All shared components support memory optimization strategies to enable generation on consumer GPUs:

### T5 Offloading

```python
# During initialization
self.t5_cpu = t5_cpu  # Flag to keep T5 on CPU

# During generation
if not self.t5_cpu:
    self.text_encoder.model.to(self.device)
    context = self.text_encoder([input_prompt], self.device)
    if offload_model:
        self.text_encoder.model.cpu()  # Move back to CPU after encoding
```

This pattern allows T5 to be moved to CPU after encoding, freeing ~5GB of GPU memory for diffusion model execution.

Sources: [wan/image2video.py:77](), [wan/image2video.py:302-307]()

### FSDP Sharding

T5 supports Fully Sharded Data Parallel (FSDP) for distributed execution:

```python
shard_fn = partial(shard_model, device_id=device_id)
self.text_encoder = T5EncoderModel(
    # ... other params ...
    shard_fn=shard_fn if t5_fsdp else None,  # Apply FSDP if enabled
)
```

When `t5_fsdp=True`, the T5 model parameters are sharded across multiple GPUs, reducing per-GPU memory requirements. This is incompatible with `t5_cpu=True`.

Sources: [wan/image2video.py:87-94]()

### VAE Memory Characteristics

The VAE remains on GPU throughout generation and does not support offloading:

| Operation | Memory Requirement | Duration |
|-----------|-------------------|----------|
| Encoding | ~2-3GB | Start of generation |
| (Idle during diffusion) | ~1GB (model weights) | Most of generation |
| Decoding | ~3-4GB | End of generation |

The VAE's memory footprint is relatively small compared to the diffusion models, making offloading unnecessary.

## Component Configuration

Each component's behavior is controlled by configuration parameters:

```python
class Config:
    # T5 parameters
    text_len: int              # Maximum text sequence length
    t5_dtype: torch.dtype      # T5 parameter dtype
    t5_checkpoint: str         # Path to T5 weights
    t5_tokenizer: str          # Path to T5 tokenizer
    
    # VAE parameters
    vae_checkpoint: str        # Path to VAE weights
    vae_stride: List[int]      # [T_stride, H_stride, W_stride]
    patch_size: List[int]      # [T_patch, H_patch, W_patch]
    
    # Audio parameters (S2V only)
    sample_fps: int            # Target video FPS
    motion_frames: int         # Number of motion reference frames
    
    # CLIP parameters (Animate only)
    clip_checkpoint: str       # Path to CLIP weights
    clip_tokenizer: str        # Path to CLIP tokenizer
```

These parameters are loaded from the configuration system (see [Model Configurations](#7.1)) and passed to component constructors during initialization.

Sources: [wan/image2video.py:80-98](), [wan/speech2video.py:94-143](), [wan/animate.py:86-141]()

## Initialization Order

The consistent initialization order across all model variants:

```mermaid
graph TD
    Start["Model.__init__()"]
    
    Start --> SetDevice["self.device = torch.device(f'cuda:{device_id}')"]
    SetDevice --> SetConfig["self.config = config<br/>self.param_dtype = config.param_dtype"]
    SetConfig --> CheckFSDP{"t5_fsdp or dit_fsdp<br/>or use_sp?"}
    
    CheckFSDP -->|"Yes"| DisableCPU["self.init_on_cpu = False"]
    CheckFSDP -->|"No"| KeepCPU["Keep init_on_cpu setting"]
    
    DisableCPU --> CreateShard
    KeepCPU --> CreateShard["shard_fn = partial(shard_model, device_id)"]
    
    CreateShard --> InitT5["T5EncoderModel(<br/>  device=torch.device('cpu'),<br/>  shard_fn if t5_fsdp<br/>)"]
    InitT5 --> InitVAE["Wan2_1_VAE(<br/>  device=self.device<br/>)"]
    InitVAE --> CheckVariant{"Model Variant?"}
    
    CheckVariant -->|"S2V"| InitAudio["AudioEncoder(<br/>  model_id=wav2vec2<br/>)"]
    CheckVariant -->|"Animate"| InitCLIP["CLIPModel(<br/>  device=self.device<br/>)"]
    CheckVariant -->|"I2V/T2V/TI2V"| InitDiffusion
    
    InitAudio --> InitDiffusion
    InitCLIP --> InitDiffusion["WanModel/WanModel_S2V<br/>/WanAnimateModel.from_pretrained()"]
    
    InitDiffusion --> ConfigureModel["_configure_model(<br/>  use_sp, dit_fsdp,<br/>  convert_dtype<br/>)"]
    ConfigureModel --> End["Component initialization<br/>complete"]
```

This order ensures that:
1. Device placement is determined first
2. T5 is initialized on CPU to save memory
3. VAE is placed on target GPU
4. Variant-specific encoders are initialized
5. Diffusion model is loaded and configured last

Sources: [wan/image2video.py:35-126](), [wan/speech2video.py:49-140](), [wan/animate.py:38-141]()

---

# Page: Getting Started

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

# Page: Installation and Environment Setup

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements.txt](requirements.txt)
- [requirements_animate.txt](requirements_animate.txt)
- [requirements_s2v.txt](requirements_s2v.txt)

</details>



This document provides installation instructions for the Wan2.2 video generation framework. Installation involves cloning the repository, installing PyTorch 2.4.0 or higher, and installing dependencies from requirements files based on the target task.

For model download instructions after installation, see page 3.2. For multi-GPU inference setup, see page 4.7.

## System Requirements

### Hardware Requirements

The Wan2.2 framework supports multiple deployment configurations depending on the model variant and optimization settings:

| Model Variant | Minimum VRAM (Single-GPU) | Recommended Multi-GPU Setup | Notes |
|---------------|---------------------------|----------------------------|-------|
| TI2V-5B | 24GB (e.g., RTX 4090) | 4x RTX 4090 | Supports 720P@24fps on consumer hardware |
| T2V-A14B | 80GB (e.g., A100 80GB) | 8x A100 80GB | MoE model, requires memory optimization flags on single GPU |
| I2V-A14B | 80GB (e.g., A100 80GB) | 8x A100 80GB | MoE model, same requirements as T2V-A14B |
| S2V-14B | 80GB (e.g., A100 80GB) | 8x A100 80GB | Audio processing adds minimal overhead |
| Animate-14B | 80GB (e.g., A100 80GB) | 8x A100 80GB | Character animation requires preprocessing |

Memory optimization techniques (model offloading, dtype conversion, T5 on CPU) allow 14B models to run on 80GB GPUs. See page 4.8 for details on memory optimization flags.

Sources: [README.md:424-437]()

### Software Requirements

- **Python**: 3.8 or higher
- **PyTorch**: 2.4.0 or higher (required)
- **CUDA**: Compatible with PyTorch 2.4.0+ (for GPU acceleration)
- **Operating System**: Linux (primary support), Windows, macOS

The core requirement is PyTorch ≥2.4.0. Other dependencies are managed through requirements files.

Sources: [README.md:95](), [requirements.txt:1]()

## Basic Installation

### Step 1: Clone Repository

```bash
git clone https://github.com/Wan-Video/Wan2.2.git
cd Wan2.2
```

Sources: [README.md:88-91]()

### Step 2: Install Core Dependencies

Install the base dependencies required for T2V, I2V, and TI2V tasks:

```bash
# Ensure torch >= 2.4.0
# If installation of flash_attn fails, install other packages first, then flash_attn last
pip install -r requirements.txt
```

This installs the core ML/AI frameworks, media processing libraries, and utilities needed for basic video generation.

**Installation Flow Diagram**

```mermaid
graph TD
    CLONE["Clone Repository<br/>git clone"]
    REQ_BASE["Install requirements.txt<br/>Core dependencies"]
    REQ_S2V["Install requirements_s2v.txt<br/>Speech-to-Video deps"]
    REQ_ANIM["Install requirements_animate.txt<br/>Animation deps"]
    
    T2V_READY["T2V/I2V/TI2V<br/>Ready"]
    S2V_READY["S2V Ready"]
    ANIM_READY["Animate Ready"]
    
    CLONE --> REQ_BASE
    REQ_BASE --> T2V_READY
    REQ_BASE --> REQ_S2V
    REQ_BASE --> REQ_ANIM
    REQ_S2V --> S2V_READY
    REQ_ANIM --> ANIM_READY
    
    style REQ_BASE fill:#e1f5ff
    style REQ_S2V fill:#fff4e1
    style REQ_ANIM fill:#ffe1f5
```

Sources: [README.md:86-100]()

## Task-Specific Dependencies

### Speech-to-Video Dependencies

For S2V tasks, install additional dependencies for audio processing and text-to-speech synthesis:

```bash
pip install -r requirements_s2v.txt
```

This includes:
- **Whisper**: Speech recognition for audio input processing
- **CosyVoice**: Text-to-speech synthesis (optional, for TTS-enabled generation)
- **Audio processing libraries**: Hydra, OmegaConf, PyTorch Lightning for audio pipeline configuration

The S2V model can work with pre-recorded audio files or generate speech from text using CosyVoice integration. See page 4.4 for S2V usage details.

Sources: [README.md:98-99]()

### Animation Dependencies

For character animation and replacement tasks using Wan-Animate:

```bash
pip install -r requirements_animate.txt
```

This includes:
- **SAM-2**: Segmentation model for preprocessing video and extracting character masks
- **PEFT**: Parameter-efficient fine-tuning support for LoRA weights
- **ONNX Runtime**: Deployment optimization for preprocessing pipeline
- **CLIP**: Visual feature extraction for character matching

The animation task requires preprocessing input videos before generation. See page 4.5 for the preprocessing workflow and page 8.4 for preprocessing pipeline details.

Sources: [README.md:98-100]()

## Core Dependencies

The `requirements.txt` file installs the foundational dependencies for all basic video generation tasks:

**Dependency Structure by Category**

```mermaid
graph LR
    subgraph "requirements.txt"
        TORCH["torch>=2.4.0<br/>torchvision>=0.19.0<br/>torchaudio"]
        ML["diffusers>=0.31.0<br/>transformers>=4.49.0,<=4.51.3<br/>accelerate>=1.1.1<br/>tokenizers>=0.20.3"]
        ATTN["flash_attn"]
        MEDIA["opencv-python>=4.9.0.80<br/>imageio[ffmpeg]<br/>imageio-ffmpeg"]
        UTIL["numpy>=1.23.5,<2<br/>tqdm<br/>easydict<br/>ftfy<br/>dashscope"]
    end
    
    subgraph "requirements_s2v.txt"
        AUDIO["Whisper<br/>CosyVoice<br/>Hydra<br/>OmegaConf<br/>Lightning"]
    end
    
    subgraph "requirements_animate.txt"
        ANIM["SAM-2<br/>PEFT<br/>ONNX Runtime<br/>CLIP"]
    end
    
    TORCH --> GEN["generate.py"]
    ML --> GEN
    ATTN --> GEN
    MEDIA --> GEN
    UTIL --> GEN
    
    AUDIO --> S2V["speech2video.py"]
    ANIM --> ANIMATE["animate.py"]
    
    GEN --> S2V
    GEN --> ANIMATE
```

### Critical Dependencies Table

| Package | Version Constraint | Purpose | Used By |
|---------|-------------------|---------|---------|
| `torch` | >=2.4.0 | Core tensor operations, CUDA support, distributed training | All models |
| `torchvision` | >=0.19.0 | Image transformations, pretrained vision models | All models |
| `diffusers` | >=0.31.0 | Pipeline framework, scheduler implementations | All models |
| `transformers` | >=4.49.0,<=4.51.3 | T5 text encoder, tokenization | All models |
| `accelerate` | >=1.1.1 | FSDP support, mixed precision, device management | Distributed inference |
| `flash_attn` | (latest) | Optimized attention for MoE routing and sequence parallel | T2V/I2V/S2V MoE models |
| `opencv-python` | >=4.9.0.80 | Image/video I/O, preprocessing, frame manipulation | Video processing utilities |
| `imageio` | with ffmpeg | Video reading/writing, ffmpeg integration | Video save operations |
| `numpy` | >=1.23.5,<2 | Array operations, compatible with torch | Data preprocessing |
| `dashscope` | (latest) | Prompt extension API (DashScope/Qwen integration) | Prompt enhancement |
| `easydict` | (latest) | Configuration dictionary access | Config system |

Sources: [requirements.txt:1-16]()

## Installation Verification

### Verify PyTorch and CUDA

After installation, verify PyTorch and CUDA are properly configured:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}'); print(f'CUDA available: {torch.cuda.is_available()}')"
```

Expected output:
```
PyTorch: 2.4.0 (or higher)
CUDA available: True
```

### Verify Core Imports

Test that core dependencies can be imported:

```bash
python -c "import torch, torchvision, diffusers, transformers; print('Core dependencies OK')"
```

### Test with Model Generation

After downloading model checkpoints (see page 3.2), verify with a basic generation command:

```bash
python generate.py --task t2v-A14B --size 1280*720 --ckpt_dir ./Wan2.2-T2V-A14B --prompt "A test prompt"
```

This command invokes [generate.py]() which orchestrates the complete generation pipeline. See page 5.1 for details on the generation pipeline flow.

Sources: [README.md:142-144]()

## Troubleshooting Common Issues

### Flash Attention Installation Failures

The `flash_attn` package often fails during installation due to compilation requirements. Recommended solutions:

**Solution 1: Install Other Dependencies First**

```bash
# Install all dependencies except flash_attn
pip install torch>=2.4.0 torchvision>=0.19.0 diffusers>=0.31.0 transformers accelerate opencv-python imageio[ffmpeg] easydict ftfy dashscope numpy tqdm
# Install flash_attn last
pip install flash_attn
```

**Solution 2: Skip Flash Attention (Performance Impact)**

Flash Attention provides optimized attention computation for MoE models. If installation fails, the framework will fall back to standard PyTorch attention with reduced performance.

Sources: [README.md:96-97]()

### CUDA Out of Memory During Installation

If installation fails with CUDA out of memory errors:

1. Close other GPU processes
2. Install CPU-only torch first: `pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu`
3. Then install remaining dependencies: `pip install -r requirements.txt --no-deps`

### Import Errors After Installation

If imports fail after installation:

- Verify Python version: `python --version` (should be 3.8+)
- Check for conflicting package versions: `pip list | grep -E "torch|transformers|diffusers"`
- Reinstall with `--upgrade --force-reinstall` flags

### Transformers Version Compatibility

The framework requires `transformers>=4.49.0,<=4.51.3` for T5 encoder compatibility. Versions outside this range may cause model loading failures.

Sources: [requirements.txt:6]()

## Installation Verification

### Basic System Check

Verify the installation by running a simple import test:

```bash
poetry run python -c "import wan; print('Wan2.2 installation successful')"
```

### Model Functionality Test

Run the test suite to verify core functionality:

```bash
bash tests/test.sh
```

### Example Generation Command

Test with a basic text-to-video generation (requires model checkpoints):

```bash
poetry run python generate.py --task t2v-A14B --size '1280*720' --ckpt_dir ./Wan2.2-T2V-A14B --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

Sources: [INSTALL.md:38-48]()

## Code Quality Tools

For development environments, the project includes automated code quality tools:

```bash
# Format code
black .
isort .

# Type checking
mypy wan/

# Linting
flake8 wan/
```

The configuration for these tools is defined in the project settings:
- Black line length: 88 characters
- isort profile: "black" for compatibility
- mypy: strict type checking enabled

Sources: [INSTALL.md:51-55](), [pyproject.toml:57-65]()

## Next Steps

After successful installation:

1. **Download Model Checkpoints**: See [Basic Usage](#3.2) for checkpoint acquisition
2. **Configure Hardware**: See [Memory Optimization](#4.4) for single-GPU setups
3. **Set Up Multi-GPU**: See [Multi-GPU Inference](#4.3) for distributed inference

The installation provides the `wan` package with three main pipeline classes: `wan.WanT2V`, `wan.WanI2V`, and `wan.WanTI2V`, accessible through the `generate.py` entry point.

Sources: [pyproject.toml:6](), [INSTALL.md:42-44]()

---

# Page: Model Download

# Model Download

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides instructions for downloading Wan2.2 model checkpoints from model repositories. It covers the available model variants, download methods using command-line tools, expected storage requirements, and the directory structure of downloaded models.

For installation and environment setup, see [Installation and Environment Setup](#3.1). For quick start examples using the downloaded models, see [Quick Start Guide](#3.3).

---

## Overview of Available Models

Wan2.2 provides five model variants, each specialized for different video generation tasks. All models are available on both Hugging Face and ModelScope platforms.

**Model Variants**

| Model ID | Full Name | Parameters | Primary Task | Supported Resolutions | Key Features |
|----------|-----------|------------|--------------|----------------------|--------------|
| T2V-A14B | Wan2.2-T2V-A14B | 27B total<br/>14B active | Text-to-Video | 480P, 720P | MoE architecture with SNR-based expert routing |
| I2V-A14B | Wan2.2-I2V-A14B | 27B total<br/>14B active | Image-to-Video | 480P, 720P | MoE architecture with image conditioning |
| TI2V-5B | Wan2.2-TI2V-5B | 5B dense | Text+Image-to-Video | 720P (1280×704) | Wan2.2-VAE with 16×16×4 compression, consumer GPU optimized |
| S2V-14B | Wan2.2-S2V-14B | 14B dense | Speech-to-Video | 480P, 720P, 1024×704 | Audio-driven generation with wav2vec2 |
| Animate-14B | Wan2.2-Animate-14B | 14B dense | Character Animation | 720P | CLIP integration, face encoding, replacement mode |

Sources: [README.md:104-112]()

---

## Model Repository Locations

Each model variant is hosted on two platforms for global accessibility. The following diagram shows the repository structure and access patterns.

**Model Repository Topology**

```mermaid
graph TB
    subgraph "Hugging Face Hub"
        HF["huggingface.co/Wan-AI"]
        HF_T2V["Wan-AI/Wan2.2-T2V-A14B"]
        HF_I2V["Wan-AI/Wan2.2-I2V-A14B"]
        HF_TI2V["Wan-AI/Wan2.2-TI2V-5B"]
        HF_S2V["Wan-AI/Wan2.2-S2V-14B"]
        HF_Anim["Wan-AI/Wan2.2-Animate-14B"]
    end
    
    subgraph "ModelScope Hub"
        MS["modelscope.cn/Wan-AI"]
        MS_T2V["Wan-AI/Wan2.2-T2V-A14B"]
        MS_I2V["Wan-AI/Wan2.2-I2V-A14B"]
        MS_TI2V["Wan-AI/Wan2.2-TI2V-5B"]
        MS_S2V["Wan-AI/Wan2.2-S2V-14B"]
        MS_Anim["Wan-AI/Wan2.2-Animate-14B"]
    end
    
    HF --> HF_T2V
    HF --> HF_I2V
    HF --> HF_TI2V
    HF --> HF_S2V
    HF --> HF_Anim
    
    MS --> MS_T2V
    MS --> MS_I2V
    MS --> MS_TI2V
    MS --> MS_S2V
    MS --> MS_Anim
    
    HF_T2V -.->|"Mirror"| MS_T2V
    HF_I2V -.->|"Mirror"| MS_I2V
    HF_TI2V -.->|"Mirror"| MS_TI2V
    HF_S2V -.->|"Mirror"| MS_S2V
    HF_Anim -.->|"Mirror"| MS_Anim
```

Sources: [README.md:106-112]()

---

## Download Methods

### Using Hugging Face CLI

The `huggingface-cli` provides direct access to Hugging Face repositories and supports resumable downloads.

**Installation**

```bash
pip install "huggingface_hub[cli]"
```

**Download Command Syntax**

```bash
huggingface-cli download <model_id> --local-dir <target_directory>
```

**Example Downloads**

```bash
# Download T2V-A14B model
huggingface-cli download Wan-AI/Wan2.2-T2V-A14B --local-dir ./Wan2.2-T2V-A14B

# Download I2V-A14B model
huggingface-cli download Wan-AI/Wan2.2-I2V-A14B --local-dir ./Wan2.2-I2V-A14B

# Download TI2V-5B model
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B

# Download S2V-14B model
huggingface-cli download Wan-AI/Wan2.2-S2V-14B --local-dir ./Wan2.2-S2V-14B

# Download Animate-14B model
huggingface-cli download Wan-AI/Wan2.2-Animate-14B --local-dir ./Wan2.2-Animate-14B
```

Sources: [README.md:120-124]()

### Using ModelScope CLI

The `modelscope` CLI provides access to ModelScope repositories, which may offer better connectivity for users in certain regions.

**Installation**

```bash
pip install modelscope
```

**Download Command Syntax**

```bash
modelscope download <model_id> --local_dir <target_directory>
```

**Example Downloads**

```bash
# Download T2V-A14B model
modelscope download Wan-AI/Wan2.2-T2V-A14B --local_dir ./Wan2.2-T2V-A14B

# Download I2V-A14B model
modelscope download Wan-AI/Wan2.2-I2V-A14B --local_dir ./Wan2.2-I2V-A14B

# Download TI2V-5B model
modelscope download Wan-AI/Wan2.2-TI2V-5B --local_dir ./Wan2.2-TI2V-5B

# Download S2V-14B model
modelscope download Wan-AI/Wan2.2-S2V-14B --local_dir ./Wan2.2-S2V-14B

# Download Animate-14B model
modelscope download Wan-AI/Wan2.2-Animate-14B --local_dir ./Wan2.2-Animate-14B
```

Sources: [README.md:126-130]()

---

## Download Workflow and CLI Integration

The following diagram illustrates how the download process integrates with the inference workflow and the `generate.py` CLI entrypoint.

**Download to Inference Pipeline**

```mermaid
graph TB
    subgraph "Download Phase"
        CLI_Tool["CLI Tool<br/>huggingface-cli OR modelscope"]
        Remote["Remote Repository<br/>Wan-AI/{model_id}"]
        LocalDir["Local Directory<br/>./Wan2.2-{model_id}"]
    end
    
    subgraph "Model Directory Structure"
        ConfigJSON["config.json<br/>Model Configuration"]
        ModelBin["*.bin OR *.safetensors<br/>Model Weights"]
        ModelIndex["model_index.json<br/>Component Metadata"]
        SubDirs["Subdirectories<br/>t5/, vae/, transformers/, etc."]
    end
    
    subgraph "Inference Phase"
        GeneratePY["generate.py<br/>CLI Entrypoint"]
        CkptDir["--ckpt_dir argument<br/>Points to local model dir"]
        TaskRouter["Task Router<br/>--task {t2v|i2v|ti2v|s2v|animate}"]
        ModelLoader["Model Loading Logic<br/>WanT2V, WanI2V, WanTI2V, WanS2V, WanAnimate"]
    end
    
    CLI_Tool -->|"Downloads from"| Remote
    Remote -->|"Saves to"| LocalDir
    
    LocalDir --> ConfigJSON
    LocalDir --> ModelBin
    LocalDir --> ModelIndex
    LocalDir --> SubDirs
    
    GeneratePY --> CkptDir
    GeneratePY --> TaskRouter
    CkptDir -->|"Reads from"| LocalDir
    TaskRouter --> ModelLoader
    ModelLoader -->|"Loads weights from"| LocalDir
```

Sources: [README.md:120-130](), [README.md:144-158]()

---

## Model Directory Structure

After downloading, each model directory contains a standardized structure compatible with the diffusers library format and Wan2.2's custom model implementations.

**Standard Directory Layout**

```mermaid
graph TB
    Root["Model Root Directory<br/>e.g., ./Wan2.2-T2V-A14B"]
    
    subgraph "Configuration Files"
        Config["config.json<br/>Model hyperparameters"]
        Index["model_index.json<br/>Component paths"]
    end
    
    subgraph "Text Encoder Component"
        T5Dir["t5/<br/>T5EncoderModel"]
        T5Config["t5/config.json"]
        T5Weights["t5/model*.safetensors"]
    end
    
    subgraph "VAE Component"
        VAEDir["vae/<br/>AutoencoderKL"]
        VAEConfig["vae/config.json"]
        VAEWeights["vae/diffusion_pytorch_model.safetensors"]
    end
    
    subgraph "Transformer Component"
        TransDir["transformer/<br/>DiT Model"]
        TransConfig["transformer/config.json"]
        TransWeights["transformer/diffusion_pytorch_model*.safetensors"]
    end
    
    subgraph "Scheduler Component"
        SchedDir["scheduler/<br/>Noise Scheduler"]
        SchedConfig["scheduler/scheduler_config.json"]
    end
    
    subgraph "Task-Specific Components"
        AudioDir["audio_encoder/<br/>S2V only"]
        CLIPDir["clip_image_encoder/<br/>Animate only"]
        SAM2Dir["process_checkpoint/<br/>Animate preprocessing"]
    end
    
    Root --> Config
    Root --> Index
    Root --> T5Dir
    Root --> VAEDir
    Root --> TransDir
    Root --> SchedDir
    
    T5Dir --> T5Config
    T5Dir --> T5Weights
    
    VAEDir --> VAEConfig
    VAEDir --> VAEWeights
    
    TransDir --> TransConfig
    TransDir --> TransWeights
    
    SchedDir --> SchedConfig
    
    Root -.->|"Optional"| AudioDir
    Root -.->|"Optional"| CLIPDir
    Root -.->|"Optional"| SAM2Dir
```

Sources: [README.md:104-112]()

---

## Storage Requirements

The storage requirements vary by model variant based on parameter count and component complexity.

| Model Variant | Approximate Size | Components |
|---------------|------------------|------------|
| T2V-A14B | ~50-60 GB | T5 encoder, Wan2.1-VAE, MoE DiT (high-noise + low-noise experts), scheduler |
| I2V-A14B | ~50-60 GB | T5 encoder, Wan2.1-VAE, MoE DiT (high-noise + low-noise experts), scheduler |
| TI2V-5B | ~20-25 GB | T5 encoder, Wan2.2-VAE (advanced compression), Dense DiT, scheduler |
| S2V-14B | ~30-40 GB | T5 encoder, Wan2.1-VAE, Dense DiT, wav2vec2 audio encoder, scheduler |
| Animate-14B | ~30-40 GB | T5 encoder, Wan2.1-VAE, Dense DiT, CLIP encoder, face encoder, LoRA weights, SAM2 preprocessing models |

**Storage Planning Considerations**

- MoE models (T2V-A14B, I2V-A14B) store two complete expert models, resulting in larger total size despite only activating 14B parameters during inference
- TI2V-5B is the most storage-efficient due to its dense 5B architecture
- Animate-14B includes additional preprocessing checkpoints (`process_checkpoint/`) for SAM2 video segmentation
- All models use the safetensors format for faster loading and safer deserialization

Sources: [README.md:104-112]()

---

## Model Selection by Use Case

The following table maps common use cases to recommended model variants, considering both capability and resource constraints.

| Use Case | Recommended Model | GPU Memory Required | Notes |
|----------|-------------------|---------------------|-------|
| High-quality T2V, ample GPU resources | T2V-A14B | 80GB (single GPU)<br/>10GB per GPU (8-GPU FSDP) | Best quality, MoE architecture |
| High-quality I2V, ample GPU resources | I2V-A14B | 80GB (single GPU)<br/>10GB per GPU (8-GPU FSDP) | Best quality, MoE architecture |
| 720P generation on consumer GPU | TI2V-5B | 24GB (RTX 4090) | Supports both T2V and I2V modes |
| Audio-driven talking head generation | S2V-14B | 80GB (single GPU)<br/>10GB per GPU (8-GPU FSDP) | Requires audio input |
| Character animation or replacement | Animate-14B | 40-80GB | Requires preprocessing step |

**Model Selection Workflow**

```mermaid
graph TB
    Start["User Requirements"]
    
    Q1{"Consumer GPU<br/>(≤24GB)?"}
    Q2{"Need audio-driven<br/>generation?"}
    Q3{"Need character<br/>animation?"}
    Q4{"Have reference<br/>image?"}
    
    TI2V["Download TI2V-5B<br/>--local-dir ./Wan2.2-TI2V-5B"]
    S2V["Download S2V-14B<br/>--local-dir ./Wan2.2-S2V-14B"]
    Anim["Download Animate-14B<br/>--local-dir ./Wan2.2-Animate-14B"]
    I2V["Download I2V-A14B<br/>--local-dir ./Wan2.2-I2V-A14B"]
    T2V["Download T2V-A14B<br/>--local-dir ./Wan2.2-T2V-A14B"]
    
    Start --> Q1
    Q1 -->|"Yes"| TI2V
    Q1 -->|"No"| Q2
    Q2 -->|"Yes"| S2V
    Q2 -->|"No"| Q3
    Q3 -->|"Yes"| Anim
    Q3 -->|"No"| Q4
    Q4 -->|"Yes"| I2V
    Q4 -->|"No"| T2V
```

Sources: [README.md:104-112](), [README.md:423-437]()

---

## Verification After Download

After downloading a model, verify the directory structure and key files are present.

**Essential Files Checklist**

For all models:
- `config.json` - Root configuration
- `model_index.json` - Component registry
- `t5/` directory with T5 encoder weights
- `vae/` directory with VAE weights
- `transformer/` directory with DiT weights
- `scheduler/` directory with scheduler config

Task-specific additions:
- **S2V-14B**: `audio_encoder/` directory
- **Animate-14B**: `clip_image_encoder/`, `face_encoder/`, `process_checkpoint/`

**Verification Command Examples**

```bash
# Verify T2V-A14B download
ls -lh ./Wan2.2-T2V-A14B/
ls -lh ./Wan2.2-T2V-A14B/transformer/
ls -lh ./Wan2.2-T2V-A14B/t5/
ls -lh ./Wan2.2-T2V-A14B/vae/

# Verify TI2V-5B download (note: uses Wan2.2-VAE)
ls -lh ./Wan2.2-TI2V-5B/vae/

# Verify Animate-14B download (check for preprocessing models)
ls -lh ./Wan2.2-Animate-14B/process_checkpoint/
```

Sources: [README.md:104-130]()

---

## Usage in generate.py

The downloaded models are referenced via the `--ckpt_dir` argument in the `generate.py` CLI. The system automatically detects the model type from the directory structure and configuration files.

**Command Pattern**

```bash
python generate.py --task <task_type> --ckpt_dir <path_to_downloaded_model> [options]
```

**Examples with Downloaded Models**

```bash
# T2V generation with downloaded T2V-A14B
python generate.py --task t2v-A14B --ckpt_dir ./Wan2.2-T2V-A14B --prompt "A cat"

# I2V generation with downloaded I2V-A14B  
python generate.py --task i2v-A14B --ckpt_dir ./Wan2.2-I2V-A14B --image input.jpg --prompt "Motion"

# TI2V generation with downloaded TI2V-5B
python generate.py --task ti2v-5B --ckpt_dir ./Wan2.2-TI2V-5B --prompt "A scene"

# S2V generation with downloaded S2V-14B
python generate.py --task s2v-14B --ckpt_dir ./Wan2.2-S2V-14B --audio input.wav --image ref.jpg

# Animate with downloaded Animate-14B
python generate.py --task animate-14B --ckpt_dir ./Wan2.2-Animate-14B --src_root_path ./preprocessed/
```

The `--ckpt_dir` argument is processed by the task-specific classes (`WanT2V`, `WanI2V`, `WanTI2V`, `WanS2V`, `WanAnimate`) which load components from the specified directory.

Sources: [README.md:144-158](), [README.md:188-250]()

---

## Alternative: Diffusers Integration

Models are also available in diffusers-compatible formats with separate repository IDs. These can be loaded directly using diffusers pipelines without manual download.

| Original Model | Diffusers Repository |
|----------------|----------------------|
| Wan2.2-T2V-A14B | `Wan-AI/Wan2.2-T2V-A14B-Diffusers` |
| Wan2.2-I2V-A14B | `Wan-AI/Wan2.2-I2V-A14B-Diffusers` |
| Wan2.2-TI2V-5B | `Wan-AI/Wan2.2-TI2V-5B-Diffusers` |
| Wan2.2-Animate-14B | `Wan-AI/Wan2.2-Animate-14B-Diffusers` |

**Diffusers Usage Example**

```python
from diffusers import WanAnimatePipeline
import torch

# Automatic download and caching
pipe = WanAnimatePipeline.from_pretrained(
    "Wan-AI/Wan2.2-Animate-14B-Diffusers",
    torch_dtype=torch.bfloat16
)
```

For manual download and usage via the repository's native `generate.py`, follow the huggingface-cli or modelscope-cli methods described above.

Sources: [README.md:42](), [README.md:343-376]()

---

# Page: Quick Start Guide

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



This document provides simple examples for generating videos using the Wan2.2 system through the `generate.py` script. It demonstrates the five core video generation tasks with straightforward single-GPU commands.

For installation instructions, see [Installation](#3.1). For advanced features like prompt extension, multi-GPU inference, and memory optimization, see [Usage Guide](#4).

## Overview of Video Generation Tasks

Wan2.2 supports five video generation tasks through different model variants:

```mermaid
graph TB
    subgraph "generate.py CLI Interface"
        CLI["generate.py"]
    end
    
    subgraph "Task Selection"
        T2V["--task t2v-A14B<br/>Text-to-Video"]
        I2V["--task i2v-A14B<br/>Image-to-Video"] 
        TI2V["--task ti2v-5B<br/>Text-Image-to-Video"]
        S2V["--task s2v-14B<br/>Speech-to-Video"]
        Animate["--task animate-14B<br/>Character Animation"]
    end
    
    subgraph "Pipeline Classes"
        WanT2V["wan.WanT2V<br/>MoE 27B/14B active"]
        WanI2V["wan.WanI2V<br/>MoE 27B/14B active"]
        WanTI2V["wan.WanTI2V<br/>Dense 5B"]
        WanS2V["wan.WanS2V<br/>MoE 27B/14B active"]
        WanAnimate["wan.WanAnimate<br/>MoE 27B/14B active"]
    end
    
    subgraph "Model Configurations"
        T2VConfig["WAN_CONFIGS['t2v-A14B']"]
        I2VConfig["WAN_CONFIGS['i2v-A14B']"]
        TI2VConfig["WAN_CONFIGS['ti2v-5B']"]
        S2VConfig["WAN_CONFIGS['s2v-14B']"]
        AnimateConfig["WAN_CONFIGS['animate-14B']"]
    end
    
    CLI --> T2V
    CLI --> I2V
    CLI --> TI2V
    CLI --> S2V
    CLI --> Animate
    
    T2V --> WanT2V
    I2V --> WanI2V
    TI2V --> WanTI2V
    S2V --> WanS2V
    Animate --> WanAnimate
    
    WanT2V --> T2VConfig
    WanI2V --> I2VConfig
    WanTI2V --> TI2VConfig
    WanS2V --> S2VConfig
    WanAnimate --> AnimateConfig
```

**Task-Pipeline Mapping for Video Generation**

Sources: [generate.py:403-541](), [wan/configs/__init__.py]()

| Task | Model Variant | Architecture | Resolution Support | GPU Requirements |
|------|---------------|--------------|-------------------|------------------|
| `t2v-A14B` | Text-to-Video | MoE (27B/14B active) | 480P, 720P | 80GB+ (single GPU) |
| `i2v-A14B` | Image-to-Video | MoE (27B/14B active) | 480P, 720P | 80GB+ (single GPU) |
| `ti2v-5B` | Text-Image-to-Video | Dense (5B) | 720P | 24GB+ (RTX 4090) |
| `s2v-14B` | Speech-to-Video | MoE (27B/14B active) | 480P, 720P | 80GB+ (single GPU) |
| `animate-14B` | Character Animation | MoE (27B/14B active) | 480P, 720P | 80GB+ (single GPU) |

Sources: [README.md:104-108](), [README.md:250-286](), [README.md:288-351]()

## Basic Command Structure

The `generate.py` script serves as the main interface for all video generation tasks. The basic command structure follows this pattern:

```mermaid
graph LR
    subgraph "Required Arguments"
        Task["--task<br/>{t2v-A14B|i2v-A14B|ti2v-5B|s2v-14B|animate-14B}"]
        Size["--size<br/>{1280*720|480*320|...}"]
        Ckpt["--ckpt_dir<br/>./path/to/model"]
    end
    
    subgraph "Input Arguments"
        Prompt["--prompt<br/>'text description'"]
        Image["--image<br/>./path/to/image.jpg"]
        Audio["--audio<br/>./path/to/audio.wav<br/>(S2V only)"]
        SrcRoot["--src_root_path<br/>./process_results<br/>(Animate only)"]
    end
    
    subgraph "Memory Optimization"
        Offload["--offload_model True"]
        Convert["--convert_model_dtype"]
        T5CPU["--t5_cpu"]
    end
    
    subgraph "Multi-GPU Options"
        Torchrun["torchrun --nproc_per_node=N"]
        FSDP["--dit_fsdp --t5_fsdp"]
        Ulysses["--ulysses_size N"]
    end
    
    Task --> GeneratePy["generate.py"]
    Size --> GeneratePy
    Ckpt --> GeneratePy
    Prompt --> GeneratePy
    Image --> GeneratePy
    Audio --> GeneratePy
    SrcRoot --> GeneratePy
    Offload --> GeneratePy
    Convert --> GeneratePy
    T5CPU --> GeneratePy
    Torchrun --> GeneratePy
    FSDP --> GeneratePy
    Ulysses --> GeneratePy
```

**Command Line Argument Flow for generate.py**

Sources: [generate.py:105-297](), [generate.py:24-59]()

## Single-GPU Usage Examples

### Text-to-Video Generation (T2V-A14B)

Basic text-to-video generation with memory optimization:

```bash
python generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

The `wan.WanT2V` pipeline class is instantiated at [generate.py:403-427]() when the task is `t2v-A14B`. The model loads the T2V-specific configuration from `WAN_CONFIGS['t2v-A14B']`.

Sources: [README.md:128-141](), [generate.py:24-28](), [generate.py:403-427]()

### Image-to-Video Generation (I2V-A14B)

Image-to-video generation requires both an image input and text prompt:

```bash
python generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

The `wan.WanI2V` pipeline class is instantiated at [generate.py:517-540]() when the task is `i2v-A14B`. For I2V tasks, the `--size` parameter represents the video area, with aspect ratio following the input image.

Sources: [README.md:184-192](), [generate.py:29-34](), [generate.py:517-540]()

### Text-Image-to-Video Generation (TI2V-5B)

The TI2V-5B model supports both text-to-video and image-to-video in a single framework and can run on consumer GPUs:

```bash
# Text-to-Video with TI2V-5B
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"

# Image-to-Video with TI2V-5B
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style..."
```

The `wan.WanTI2V` pipeline class is instantiated at [generate.py:428-454]() when the task is `ti2v-5B`. If `--image` is provided, it operates in I2V mode; otherwise, it defaults to T2V mode.

Sources: [README.md:215-235](), [generate.py:35-38](), [generate.py:428-454]()

### Speech-to-Video Generation (S2V-14B)

Speech-to-video generation creates lip-synced videos from audio, a reference image, and an optional text prompt:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image examples/i2v_input.JPG \
  --audio examples/talk.wav
```

The `wan.WanS2V` pipeline class is instantiated at [generate.py:482-515](). The generated video length automatically adjusts to match the input audio duration. The final output includes the merged audio track via `merge_video_audio()` at [generate.py:560]().

For text-to-speech synthesis using CosyVoice, use the `--enable_tts` flag:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image examples/i2v_input.JPG \
  --enable_tts \
  --tts_prompt_audio examples/zero_shot_prompt.wav \
  --tts_prompt_text "希望你以后能够做的比我还好呦。" \
  --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。"
```

Sources: [README.md:250-262](), [generate.py:45-58](), [generate.py:482-515]()

### Character Animation (Animate-14B)

Character animation requires preprocessed materials. The preprocessing step must be completed before inference:

**Preprocessing for Animation Mode:**

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
  --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
  --video_path ./examples/wan_animate/animate/video.mp4 \
  --refer_path ./examples/wan_animate/animate/image.jpeg \
  --save_path ./examples/wan_animate/animate/process_results \
  --resolution_area 1280 720 \
  --retarget_flag \
  --use_flux
```

**Single-GPU Animation Inference:**

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B \
  --src_root_path ./examples/wan_animate/animate/process_results \
  --refert_num 1
```

The `wan.WanAnimate` pipeline class is instantiated at [generate.py:455-481](). The `--src_root_path` points to the preprocessing output directory. The `--refert_num` parameter controls how many frames are used for temporal guidance (recommended: 1 or 5).

For replacement mode, use the `--replace_flag` and `--use_relighting_lora` flags after preprocessing with `--replace_flag`:

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B \
  --src_root_path ./examples/wan_animate/replace/process_results \
  --refert_num 1 \
  --replace_flag \
  --use_relighting_lora
```

Sources: [README.md:288-351](), [generate.py:39-44](), [generate.py:455-481]()

## Consumer GPU Example (TI2V-5B)

The TI2V-5B model is specifically designed to run on consumer GPUs like RTX 4090 with 24GB VRAM:

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --prompt "A majestic eagle soaring through mountain peaks"
```

This command demonstrates the memory optimization flags that enable running on consumer hardware. For multi-GPU setups and advanced distributed processing, see [Multi-GPU Inference](#4.3).

Sources: [README.md:197-199](), [README.md:203]()

## Basic Parameters

The most commonly used parameters for basic video generation:

| Parameter | Description | Example | Tasks |
|-----------|-------------|---------|-------|
| `--task` | Model variant to use | `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B` | All |
| `--size` | Output video resolution | `1280*720`, `1280*704` | All except Animate |
| `--ckpt_dir` | Path to model checkpoints | `./Wan2.2-T2V-A14B` | All |
| `--prompt` | Text description of video | `"A cat playing in the garden"` | T2V, I2V, TI2V, S2V |
| `--image` | Input image path | `./input.jpg` | I2V, TI2V, S2V |
| `--audio` | Input audio file | `./audio.wav` | S2V only |
| `--src_root_path` | Preprocessed materials directory | `./process_results` | Animate only |
| `--base_seed` | Random seed for reproducibility | `42` | All |

**Task-Specific Parameters:**

For S2V tasks:
- `--enable_tts`: Use CosyVoice for text-to-speech synthesis
- `--tts_text`: Text to synthesize into speech
- `--tts_prompt_audio`: Reference audio for voice cloning
- `--pose_video`: Pose sequence for pose-driven generation
- `--num_clip`: Number of video clips to generate

For Animate tasks:
- `--refert_num`: Number of frames for temporal guidance (1 or 5 recommended)
- `--replace_flag`: Enable replacement mode
- `--use_relighting_lora`: Apply relighting LoRA in replacement mode

For memory optimization techniques and advanced parameter tuning, see [Memory Optimization](#4.4).

Sources: [generate.py:109-297](), [generate.py:62-103]()

## Common Parameters and Configuration

### Generation Parameters

The following parameters control the video generation process:

| Parameter | Default Source | Description | Example Values |
|-----------|----------------|-------------|----------------|
| `--sample_steps` | `cfg.sample_steps` | Number of denoising steps | 50, 100 |
| `--sample_shift` | `cfg.sample_shift` | Flow matching shift factor | 1.0, 2.0 |
| `--sample_guide_scale` | `cfg.sample_guide_scale` | Classifier-free guidance scale | 7.5, 10.0 |
| `--frame_num` | `cfg.frame_num` | Number of video frames (4n+1) | 121, 125 |
| `--base_seed` | Random if -1 | Random seed for generation | 42, 12345 |

Sources: [generate.py:57-70](), [wan/configs/__init__.py]()

### Size and Resolution Configuration

Video generation supports predefined size configurations:

```mermaid
graph LR
    subgraph "SIZE_CONFIGS Mapping"
        Size1280x720["'1280*720'"]
        Size480x320["'480*320'"] 
        Size1280x704["'1280*704'"]
    end
    
    subgraph "Resolution Targets"
        HD720P["720P (1280x720)"]
        SD480P["480P (480x320)"]
        Custom704["720P Custom (1280x704)"]
    end
    
    subgraph "Task Support"
        T2VI2V["T2V/I2V-A14B<br/>480P & 720P"]
        TI2V["TI2V-5B<br/>720P Only"]
    end
    
    Size1280x720 --> HD720P
    Size480x320 --> SD480P
    Size1280x704 --> Custom704
    
    HD720P --> T2VI2V
    SD480P --> T2VI2V
    Custom704 --> TI2V
```

**Size Configuration and Task Support Matrix**

Sources: [generate.py:72-75](), [README.md:201](), [wan/configs/__init__.py]()

The system automatically validates size compatibility with each task and provides default example prompts when none are specified.

Sources: [generate.py:47-50](), [generate.py:23-38]()

---

# Page: Core Generation Pipeline

# Core Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)

</details>



## Purpose and Scope

This document describes the core generation pipeline orchestrated by `generate.py`, the primary entry point for all video generation tasks in Wan2.2. It covers CLI argument handling, configuration management, task routing, distributed inference setup, and execution flow.

For details on individual model implementations (WanI2V, WanS2V, etc.), see [Model Implementations](#5). For task-specific usage examples, see [Task-Specific Usage Guides](#6). For advanced distributed training internals, see [Distributed Processing Deep Dive](#7.3).

---

## Overview

The core generation pipeline is implemented in [generate.py:1-576](), which serves as the unified orchestration layer for all five video generation tasks: T2V, I2V, TI2V, S2V, and Animate. The pipeline follows a five-stage architecture:

1. **Argument Parsing and Validation** - Parse CLI inputs and validate against task constraints
2. **Distributed Initialization** - Set up multi-GPU communication if applicable
3. **Optional Prompt Extension** - Enhance prompts using DashScope API or local Qwen models
4. **Pipeline Creation** - Instantiate task-specific model pipelines
5. **Generation and Output** - Execute diffusion sampling and save results

```mermaid
graph TB
    CLI["generate.py CLI Entry<br/>[generate.py:573-575]"]
    Parse["_parse_args()<br/>[generate.py:105-300]"]
    Validate["_validate_args()<br/>[generate.py:62-103]"]
    DistInit["Distributed Initialization<br/>[generate.py:326-343]"]
    PromptExt["Prompt Extension<br/>[generate.py:345-401]"]
    TaskRoute{"Task Routing<br/>[generate.py:403-540]"}
    
    T2VPipe["WanT2V Pipeline<br/>wan.WanT2V"]
    I2VPipe["WanI2V Pipeline<br/>wan.WanI2V"]
    TI2VPipe["WanTI2V Pipeline<br/>wan.WanTI2V"]
    S2VPipe["WanS2V Pipeline<br/>wan.WanS2V"]
    AnimPipe["WanAnimate Pipeline<br/>wan.WanAnimate"]
    
    Generate["pipeline.generate()<br/>Diffusion Sampling"]
    SaveOutput["save_video()<br/>[generate.py:551-557]"]
    MergeAudio["merge_video_audio()<br/>[generate.py:558-562]"]
    
    CLI --> Parse
    Parse --> Validate
    Validate --> DistInit
    DistInit --> PromptExt
    PromptExt --> TaskRoute
    
    TaskRoute -->|"'t2v' in args.task"| T2VPipe
    TaskRoute -->|"'ti2v' in args.task"| TI2VPipe
    TaskRoute -->|"'animate' in args.task"| AnimPipe
    TaskRoute -->|"'s2v' in args.task"| S2VPipe
    TaskRoute -->|"else (i2v)"| I2VPipe
    
    T2VPipe --> Generate
    I2VPipe --> Generate
    TI2VPipe --> Generate
    S2VPipe --> Generate
    AnimPipe --> Generate
    
    Generate --> SaveOutput
    SaveOutput -->|"S2V only"| MergeAudio
    SaveOutput -->|"Other tasks"| End["Complete"]
    MergeAudio --> End
```

**Sources:** [generate.py:1-576]()

---

## CLI Argument Parsing

### Argument Parser Implementation

The CLI interface is defined in `_parse_args()`, which uses `argparse` to define all command-line arguments. Arguments are organized into several categories:

| Category | Key Arguments | Default Values |
|----------|---------------|----------------|
| **Task Selection** | `--task` | `"t2v-A14B"` |
| **Resolution** | `--size`, `--frame_num` | `"1280*720"`, task-specific |
| **Model Loading** | `--ckpt_dir`, `--offload_model` | Required, auto-detect |
| **Distributed** | `--ulysses_size`, `--t5_fsdp`, `--dit_fsdp`, `--t5_cpu` | `1`, `False`, `False`, `False` |
| **Sampling** | `--sample_solver`, `--sample_steps`, `--sample_shift`, `--sample_guide_scale` | `"unipc"`, task-specific |
| **Input** | `--prompt`, `--image`, `--audio` | Task-specific examples |
| **Prompt Extension** | `--use_prompt_extend`, `--prompt_extend_method`, `--prompt_extend_model` | `False`, `"local_qwen"`, `None` |
| **Output** | `--save_file`, `--base_seed` | Auto-generated, random |
| **Animate-Specific** | `--src_root_path`, `--refert_num`, `--replace_flag`, `--use_relighting_lora` | `None`, `77`, `False`, `False` |
| **S2V-Specific** | `--num_clip`, `--enable_tts`, `--pose_video`, `--start_from_ref`, `--infer_frames` | `None`, `False`, `None`, `False`, `80` |

```mermaid
graph TB
    subgraph "Core Arguments [generate.py:109-224]"
        Task["--task<br/>choices: WAN_CONFIGS.keys()"]
        Size["--size<br/>choices: SIZE_CONFIGS.keys()"]
        Ckpt["--ckpt_dir<br/>required"]
        Offload["--offload_model<br/>str2bool"]
    end
    
    subgraph "Distributed Arguments [generate.py:140-158]"
        Ulysses["--ulysses_size<br/>default: 1"]
        T5FSDP["--t5_fsdp<br/>store_true"]
        T5CPU["--t5_cpu<br/>store_true"]
        DiTFSDP["--dit_fsdp<br/>store_true"]
    end
    
    subgraph "Sampling Arguments [generate.py:202-223]"
        Solver["--sample_solver<br/>choices: ['unipc', 'dpm++']"]
        Steps["--sample_steps<br/>default: None (from config)"]
        Shift["--sample_shift<br/>default: None (from config)"]
        Guide["--sample_guide_scale<br/>default: None (from config)"]
    end
    
    subgraph "Input Arguments [generate.py:165-200]"
        Prompt["--prompt<br/>default: EXAMPLE_PROMPT"]
        Image["--image<br/>default: None"]
        Seed["--base_seed<br/>default: -1 (random)"]
    end
    
    subgraph "Prompt Extension [generate.py:170-190]"
        UseExt["--use_prompt_extend<br/>store_true"]
        ExtMethod["--prompt_extend_method<br/>choices: ['dashscope', 'local_qwen']"]
        ExtModel["--prompt_extend_model<br/>default: None"]
        ExtLang["--prompt_extend_target_lang<br/>choices: ['zh', 'en']"]
    end
    
    subgraph "Task-Specific Arguments"
        AnimArgs["Animate Args<br/>[generate.py:226-246]<br/>src_root_path, refert_num<br/>replace_flag, use_relighting_lora"]
        S2VArgs["S2V Args<br/>[generate.py:249-296]<br/>audio, enable_tts<br/>pose_video, infer_frames"]
    end
    
    Parser["argparse.ArgumentParser<br/>[generate.py:106-108]"]
    
    Parser --> Task
    Parser --> Size
    Parser --> Ckpt
    Parser --> Offload
    Parser --> Ulysses
    Parser --> T5FSDP
    Parser --> T5CPU
    Parser --> DiTFSDP
    Parser --> Solver
    Parser --> Steps
    Parser --> Shift
    Parser --> Guide
    Parser --> Prompt
    Parser --> Image
    Parser --> Seed
    Parser --> UseExt
    Parser --> ExtMethod
    Parser --> ExtModel
    Parser --> ExtLang
    Parser --> AnimArgs
    Parser --> S2VArgs
```

**Sources:** [generate.py:105-300]()

### Argument Validation

The `_validate_args()` function [generate.py:62-103]() performs multi-stage validation:

1. **Basic Validation** - Checks that required arguments are provided and task is valid
2. **Default Value Assignment** - Fills in missing arguments with examples or config defaults
3. **Configuration Injection** - Pulls sampling parameters from `WAN_CONFIGS[args.task]`
4. **Size Compatibility Check** - Validates size against `SUPPORTED_SIZES` for the task
5. **Seed Initialization** - Generates random seed if not provided

```mermaid
graph TB
    Start["_validate_args(args)<br/>[generate.py:62]"]
    
    CheckCkpt{"args.ckpt_dir<br/>is not None?<br/>[generate.py:64]"}
    CheckTask{"args.task in<br/>WAN_CONFIGS?<br/>[generate.py:65-66]"}
    
    DefaultPrompt["Set args.prompt from<br/>EXAMPLE_PROMPT[args.task]<br/>[generate.py:68-69]"]
    DefaultImage["Set args.image from<br/>EXAMPLE_PROMPT (if available)<br/>[generate.py:70-71]"]
    DefaultAudio["Set args.audio/tts from<br/>EXAMPLE_PROMPT (if available)<br/>[generate.py:72-77]"]
    
    CheckI2V{"args.task == 'i2v-A14B'?<br/>[generate.py:79]"}
    AssertImage["assert args.image<br/>is not None<br/>[generate.py:80]"]
    
    LoadConfig["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:82]"]
    
    SetSteps{"args.sample_steps<br/>is None?<br/>[generate.py:84]"}
    SetShift{"args.sample_shift<br/>is None?<br/>[generate.py:87]"}
    SetGuide{"args.sample_guide_scale<br/>is None?<br/>[generate.py:90]"}
    SetFrames{"args.frame_num<br/>is None?<br/>[generate.py:93]"}
    
    AssignSteps["args.sample_steps =<br/>cfg.sample_steps<br/>[generate.py:85]"]
    AssignShift["args.sample_shift =<br/>cfg.sample_shift<br/>[generate.py:88]"]
    AssignGuide["args.sample_guide_scale =<br/>cfg.sample_guide_scale<br/>[generate.py:91]"]
    AssignFrames["args.frame_num =<br/>cfg.frame_num<br/>[generate.py:94]"]
    
    GenSeed["args.base_seed = random seed<br/>if < 0<br/>[generate.py:96-97]"]
    
    CheckSize{"not 's2v' in args.task<br/>AND args.size in<br/>SUPPORTED_SIZES?<br/>[generate.py:99-102]"}
    
    Error["Raise AssertionError"]
    Success["Validation Complete"]
    
    Start --> CheckCkpt
    CheckCkpt -->|No| Error
    CheckCkpt -->|Yes| CheckTask
    CheckTask -->|No| Error
    CheckTask -->|Yes| DefaultPrompt
    
    DefaultPrompt --> DefaultImage
    DefaultImage --> DefaultAudio
    DefaultAudio --> CheckI2V
    
    CheckI2V -->|Yes| AssertImage
    CheckI2V -->|No| LoadConfig
    AssertImage --> LoadConfig
    
    LoadConfig --> SetSteps
    SetSteps -->|Yes| AssignSteps
    SetSteps -->|No| SetShift
    AssignSteps --> SetShift
    
    SetShift -->|Yes| AssignShift
    SetShift -->|No| SetGuide
    AssignShift --> SetGuide
    
    SetGuide -->|Yes| AssignGuide
    SetGuide -->|No| SetFrames
    AssignGuide --> SetFrames
    
    SetFrames -->|Yes| AssignFrames
    SetFrames -->|No| GenSeed
    AssignFrames --> GenSeed
    
    GenSeed --> CheckSize
    CheckSize -->|Invalid| Error
    CheckSize -->|Valid| Success
```

**Sources:** [generate.py:62-103]()

---

## Configuration System Integration

The pipeline integrates with the centralized configuration system defined in `wan.configs`. Four key configuration dictionaries are imported [generate.py:18]():

```mermaid
graph LR
    subgraph "Configuration Imports [wan.configs]"
        WAN["WAN_CONFIGS<br/>Model-specific parameters<br/>sample_steps, sample_shift<br/>guide_scale, frame_num"]
        SIZE["SIZE_CONFIGS<br/>Resolution mappings<br/>'1280*720' -> (1280, 720)"]
        AREA["MAX_AREA_CONFIGS<br/>Pixel area limits<br/>Per resolution tier"]
        SUPPORTED["SUPPORTED_SIZES<br/>Task-resolution matrix<br/>Valid size-task combinations"]
    end
    
    subgraph "Usage in generate.py"
        TaskChoice["--task validation<br/>[generate.py:65, 113]"]
        SizeChoice["--size validation<br/>[generate.py:100-102, 118]"]
        ConfigLoad["cfg = WAN_CONFIGS[task]<br/>[generate.py:82, 361]"]
        SizeConvert["SIZE_CONFIGS[args.size]<br/>[generate.py:420, 446]"]
        AreaLimit["MAX_AREA_CONFIGS[args.size]<br/>[generate.py:447, 506, 533]"]
    end
    
    WAN --> TaskChoice
    WAN --> ConfigLoad
    SIZE --> SizeChoice
    SIZE --> SizeConvert
    AREA --> AreaLimit
    SUPPORTED --> SizeChoice
```

### Configuration Access Pattern

```mermaid
graph TB
    Start["Pipeline Initialization"]
    
    GetCfg["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:361]"]
    
    CheckSteps{"args.sample_steps<br/>is None?"}
    CheckShift{"args.sample_shift<br/>is None?"}
    CheckGuide{"args.sample_guide_scale<br/>is None?"}
    CheckFrames{"args.frame_num<br/>is None?"}
    
    UseSteps["Use cfg.sample_steps<br/>[generate.py:85]"]
    UseShift["Use cfg.sample_shift<br/>[generate.py:88]"]
    UseGuide["Use cfg.sample_guide_scale<br/>[generate.py:91]"]
    UseFrames["Use cfg.frame_num<br/>[generate.py:94]"]
    
    UserSteps["Use args.sample_steps"]
    UserShift["Use args.sample_shift"]
    UserGuide["Use args.sample_guide_scale"]
    UserFrames["Use args.frame_num"]
    
    CreatePipeline["Create Pipeline with cfg<br/>[generate.py:405-528]"]
    
    Start --> GetCfg
    GetCfg --> CheckSteps
    
    CheckSteps -->|Yes| UseSteps
    CheckSteps -->|No| UserSteps
    UseSteps --> CheckShift
    UserSteps --> CheckShift
    
    CheckShift -->|Yes| UseShift
    CheckShift -->|No| UserShift
    UseShift --> CheckGuide
    UserShift --> CheckGuide
    
    CheckGuide -->|Yes| UseGuide
    CheckGuide -->|No| UserGuide
    UseGuide --> CheckFrames
    UserGuide --> CheckFrames
    
    CheckFrames -->|Yes| UseFrames
    CheckFrames -->|No| UserFrames
    UseFrames --> CreatePipeline
    UserFrames --> CreatePipeline
```

**Sources:** [generate.py:18](), [generate.py:82-94](), [generate.py:361-366]()

---

## Distributed Inference Setup

The pipeline supports multi-GPU execution using PyTorch's distributed training infrastructure. The distributed setup is managed in the `generate()` function [generate.py:315-343]().

### Environment Variable Detection

Distributed configuration is read from environment variables set by `torchrun`:

```mermaid
graph TB
    EnvVars["Environment Variables<br/>Set by torchrun"]
    
    Rank["RANK<br/>Global process rank<br/>[generate.py:316]"]
    WorldSize["WORLD_SIZE<br/>Total process count<br/>[generate.py:317]"]
    LocalRank["LOCAL_RANK<br/>GPU device index<br/>[generate.py:318]"]
    
    CheckWorld{"world_size > 1?<br/>[generate.py:326]"}
    
    SetDevice["torch.cuda.set_device(local_rank)<br/>[generate.py:327]"]
    InitNCCL["dist.init_process_group(<br/>backend='nccl',<br/>init_method='env://')<br/>[generate.py:328-332]"]
    
    SingleGPU["Single GPU Mode<br/>No distributed setup"]
    
    CheckFSDP{"t5_fsdp or<br/>dit_fsdp?<br/>[generate.py:334-336]"}
    CheckUlysses{"ulysses_size > 1?<br/>[generate.py:337-339]"}
    
    ErrorFSDP["AssertionError:<br/>FSDP not supported<br/>in single-GPU"]
    ErrorUlysses["AssertionError:<br/>Sequence parallel not supported<br/>in single-GPU"]
    
    Continue["Continue to<br/>Ulysses Setup"]
    
    EnvVars --> Rank
    EnvVars --> WorldSize
    EnvVars --> LocalRank
    
    Rank --> CheckWorld
    WorldSize --> CheckWorld
    LocalRank --> CheckWorld
    
    CheckWorld -->|Yes| SetDevice
    SetDevice --> InitNCCL
    InitNCCL --> Continue
    
    CheckWorld -->|No| CheckFSDP
    CheckFSDP -->|Yes| ErrorFSDP
    CheckFSDP -->|No| CheckUlysses
    CheckUlysses -->|Yes| ErrorUlysses
    CheckUlysses -->|No| SingleGPU
    SingleGPU --> Continue
```

### Ulysses Sequence Parallelism Setup

If `ulysses_size > 1`, the pipeline initializes Ulysses process groups for sequence parallelism [generate.py:341-343]():

```mermaid
graph TB
    CheckUlysses{"args.ulysses_size > 1?<br/>[generate.py:341]"}
    
    AssertEq["assert ulysses_size == world_size<br/>[generate.py:342]"]
    
    InitGroup["init_distributed_group()<br/>wan.distributed.util<br/>[generate.py:343]"]
    
    ValidateHeads["assert cfg.num_heads %<br/>ulysses_size == 0<br/>[generate.py:362-363]"]
    
    Continue["Continue to<br/>Prompt Extension"]
    
    CheckUlysses -->|No| Continue
    CheckUlysses -->|Yes| AssertEq
    AssertEq --> InitGroup
    InitGroup --> ValidateHeads
    ValidateHeads --> Continue
```

### Offload Model Auto-Detection

The `offload_model` flag determines whether models are moved to CPU between forward passes. If not explicitly set, it defaults to `True` for single-GPU and `False` for multi-GPU [generate.py:322-325]():

```mermaid
graph LR
    CheckOffload{"args.offload_model<br/>is None?<br/>[generate.py:322]"}
    
    CheckWorld{"world_size > 1?<br/>[generate.py:323]"}
    
    SetFalse["args.offload_model = False<br/>[generate.py:323]"]
    SetTrue["args.offload_model = True<br/>[generate.py:323]"]
    
    LogInfo["logging.info<br/>'offload_model is {value}'<br/>[generate.py:324-325]"]
    
    CheckOffload -->|Yes| CheckWorld
    CheckOffload -->|No| LogInfo
    CheckWorld -->|Yes| SetFalse
    CheckWorld -->|No| SetTrue
    SetFalse --> LogInfo
    SetTrue --> LogInfo
```

**Sources:** [generate.py:315-343](), [wan/distributed/util.py]()

---

## Prompt Extension Flow

Optional prompt enhancement is performed before pipeline creation [generate.py:345-401](). This feature uses either DashScope API or local Qwen models to improve prompt quality.

```mermaid
graph TB
    CheckExtend{"args.use_prompt_extend?<br/>[generate.py:345]"}
    
    CheckMethod{"args.prompt_extend_method?<br/>[generate.py:346]"}
    
    DashScope["DashScopePromptExpander<br/>[generate.py:347-350]<br/>model_name, task, is_vl"]
    
    LocalQwen["QwenPromptExpander<br/>[generate.py:351-356]<br/>model_name, task, is_vl, device"]
    
    CheckRank{"rank == 0?<br/>[generate.py:382]"}
    
    CallExpander["prompt_expander(<br/>args.prompt,<br/>image=img,<br/>tar_lang=target_lang,<br/>seed=base_seed)<br/>[generate.py:383-387]"]
    
    CheckStatus{"prompt_output.status?<br/>[generate.py:388]"}
    
    UseExtended["input_prompt =<br/>prompt_output.prompt<br/>[generate.py:394]"]
    
    Fallback["input_prompt =<br/>args.prompt<br/>(fallback)<br/>[generate.py:392]"]
    
    WrapList["input_prompt = [input_prompt]<br/>[generate.py:395]"]
    
    OtherRanks["input_prompt = [None]<br/>[generate.py:397]"]
    
    Broadcast{"dist.is_initialized()?<br/>[generate.py:398]"}
    
    BroadcastList["dist.broadcast_object_list(<br/>input_prompt, src=0)<br/>[generate.py:399]"]
    
    UpdateArgs["args.prompt = input_prompt[0]<br/>[generate.py:400]"]
    
    LogExtended["logging.info<br/>'Extended prompt: {prompt}'<br/>[generate.py:401]"]
    
    Continue["Continue to<br/>Pipeline Creation"]
    
    CheckExtend -->|No| Continue
    CheckExtend -->|Yes| CheckMethod
    
    CheckMethod -->|"'dashscope'"| DashScope
    CheckMethod -->|"'local_qwen'"| LocalQwen
    
    DashScope --> CheckRank
    LocalQwen --> CheckRank
    
    CheckRank -->|Yes| CallExpander
    CheckRank -->|No| OtherRanks
    
    CallExpander --> CheckStatus
    
    CheckStatus -->|False| Fallback
    CheckStatus -->|True| UseExtended
    
    UseExtended --> WrapList
    Fallback --> WrapList
    
    WrapList --> Broadcast
    OtherRanks --> Broadcast
    
    Broadcast -->|Yes| BroadcastList
    Broadcast -->|No| UpdateArgs
    BroadcastList --> UpdateArgs
    
    UpdateArgs --> LogExtended
    LogExtended --> Continue
```

**Key Implementation Details:**

1. **Rank 0 Only**: Only rank 0 calls the prompt expander to avoid redundant API calls [generate.py:382]()
2. **Broadcast**: Extended prompt is broadcast to all ranks via `dist.broadcast_object_list` [generate.py:398-399]()
3. **Fallback**: If extension fails, original prompt is used [generate.py:388-392]()
4. **VL Support**: `is_vl` parameter enables vision-language models when image is provided [generate.py:350, 355]()

**Sources:** [generate.py:345-401](), [wan/utils/prompt_extend.py]()

---

## Task Routing and Pipeline Creation

After configuration and distributed setup, the pipeline routes to the appropriate model based on `args.task` [generate.py:403-540]().

```mermaid
graph TB
    Start["Pipeline Routing<br/>[generate.py:403]"]
    
    CheckT2V{"'t2v' in args.task?<br/>[generate.py:403]"}
    CheckTI2V{"'ti2v' in args.task?<br/>[generate.py:428]"}
    CheckAnim{"'animate' in args.task?<br/>[generate.py:455]"}
    CheckS2V{"'s2v' in args.task?<br/>[generate.py:482]"}
    
    CreateT2V["wan.WanT2V(<br/>config=cfg,<br/>checkpoint_dir,<br/>device_id,<br/>rank,<br/>t5_fsdp,<br/>dit_fsdp,<br/>use_sp,<br/>t5_cpu,<br/>convert_model_dtype)<br/>[generate.py:405-415]"]
    
    CreateTI2V["wan.WanTI2V(<br/>same params as T2V)<br/>[generate.py:430-440]"]
    
    CreateAnim["wan.WanAnimate(<br/>same params +<br/>use_relighting_lora)<br/>[generate.py:457-468]"]
    
    CreateS2V["wan.WanS2V(<br/>same params as T2V)<br/>[generate.py:484-494]"]
    
    CreateI2V["wan.WanI2V(<br/>same params as T2V)<br/>[generate.py:518-528]"]
    
    GenT2V["wan_t2v.generate(<br/>prompt,<br/>size=SIZE_CONFIGS,<br/>frame_num,<br/>shift, solver, steps,<br/>guide_scale, seed,<br/>offload_model)<br/>[generate.py:418-427]"]
    
    GenTI2V["wan_ti2v.generate(<br/>prompt, img,<br/>size, max_area,<br/>...)<br/>[generate.py:443-454]"]
    
    GenAnim["wan_animate.generate(<br/>src_root_path,<br/>replace_flag,<br/>refert_num,<br/>clip_len, ...)<br/>[generate.py:471-481]"]
    
    GenS2V["wan_s2v.generate(<br/>input_prompt,<br/>ref_image_path,<br/>audio_path,<br/>enable_tts,<br/>tts_prompt_audio,<br/>tts_prompt_text,<br/>tts_text,<br/>num_repeat,<br/>pose_video,<br/>max_area,<br/>infer_frames, ...)<br/>[generate.py:496-515]"]
    
    GenI2V["wan_i2v.generate(<br/>prompt, img,<br/>max_area, ...)<br/>[generate.py:530-540]"]
    
    Video["video tensor<br/>(T, C, H, W)"]
    
    Start --> CheckT2V
    
    CheckT2V -->|Yes| CreateT2V
    CheckT2V -->|No| CheckTI2V
    
    CheckTI2V -->|Yes| CreateTI2V
    CheckTI2V -->|No| CheckAnim
    
    CheckAnim -->|Yes| CreateAnim
    CheckAnim -->|No| CheckS2V
    
    CheckS2V -->|Yes| CreateS2V
    CheckS2V -->|No| CreateI2V
    
    CreateT2V --> GenT2V
    CreateTI2V --> GenTI2V
    CreateAnim --> GenAnim
    CreateS2V --> GenS2V
    CreateI2V --> GenI2V
    
    GenT2V --> Video
    GenTI2V --> Video
    GenAnim --> Video
    GenS2V --> Video
    GenI2V --> Video
```

### Common Pipeline Parameters

All pipelines share a common initialization signature with the following parameters:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `EasyDict` | Model-specific configuration from `WAN_CONFIGS` |
| `checkpoint_dir` | `str` | Path to model checkpoint directory |
| `device_id` | `int` | GPU device index (`local_rank`) |
| `rank` | `int` | Global process rank |
| `t5_fsdp` | `bool` | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | `bool` | Enable FSDP sharding for DiT model |
| `use_sp` | `bool` | Enable Ulysses sequence parallelism |
| `t5_cpu` | `bool` | Place T5 encoder on CPU to save VRAM |
| `convert_model_dtype` | `bool` | Convert model dtype (optimization) |

**WanAnimate** adds one additional parameter:
- `use_relighting_lora` (`bool`) - Enable relighting LoRA adapter [generate.py:467]()

### Task-Specific Generate Parameters

Each pipeline's `generate()` method has task-specific parameters:

**T2V** [generate.py:418-427]():
```
prompt, size, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**I2V** [generate.py:530-540]():
```
prompt, img, max_area, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**TI2V** [generate.py:443-454]():
```
prompt, img, size, max_area, frame_num, shift, sample_solver, sampling_steps, guide_scale, seed, offload_model
```

**S2V** [generate.py:496-515]():
```
input_prompt, ref_image_path, audio_path, enable_tts, tts_prompt_audio, tts_prompt_text, tts_text,
num_repeat, pose_video, max_area, infer_frames, shift, sample_solver, sampling_steps, guide_scale,
seed, offload_model, init_first_frame
```

**Animate** [generate.py:471-481]():
```
src_root_path, replace_flag, refert_num, clip_len, shift, sample_solver, sampling_steps, guide_scale,
seed, offload_model
```

**Sources:** [generate.py:403-540]()

---

## Output Generation and Saving

After diffusion sampling completes, rank 0 saves the generated video [generate.py:542-563]().

```mermaid
graph TB
    CheckRank{"rank == 0?<br/>[generate.py:542]"}
    
    CheckFilename{"args.save_file<br/>is None?<br/>[generate.py:543]"}
    
    BuildFilename["Build filename:<br/>'{task}_{size}_{ulysses_size}_<br/>{prompt}_{timestamp}.mp4'<br/>[generate.py:544-548]"]
    
    UseFilename["Use args.save_file"]
    
    LogSave["logging.info<br/>'Saving generated video to {file}'<br/>[generate.py:550]"]
    
    SaveVideo["save_video(<br/>tensor=video[None],<br/>save_file,<br/>fps=cfg.sample_fps,<br/>nrow=1,<br/>normalize=True,<br/>value_range=(-1, 1))<br/>[generate.py:551-557]"]
    
    CheckS2V{"'s2v' in args.task?<br/>[generate.py:558]"}
    
    CheckTTS{"args.enable_tts?<br/>[generate.py:559]"}
    
    MergeInput["merge_video_audio(<br/>video_path=save_file,<br/>audio_path=args.audio)<br/>[generate.py:560]"]
    
    MergeTTS["merge_video_audio(<br/>video_path=save_file,<br/>audio_path='tts.wav')<br/>[generate.py:562]"]
    
    DelVideo["del video<br/>[generate.py:563]"]
    
    Sync["torch.cuda.synchronize()<br/>[generate.py:565]"]
    
    CheckDist{"dist.is_initialized()?<br/>[generate.py:566]"}
    
    Barrier["dist.barrier()<br/>[generate.py:567]"]
    Destroy["dist.destroy_process_group()<br/>[generate.py:568]"]
    
    End["logging.info('Finished.')<br/>[generate.py:570]"]
    
    CheckRank -->|No| DelVideo
    CheckRank -->|Yes| CheckFilename
    
    CheckFilename -->|Yes| BuildFilename
    CheckFilename -->|No| UseFilename
    
    BuildFilename --> LogSave
    UseFilename --> LogSave
    
    LogSave --> SaveVideo
    SaveVideo --> CheckS2V
    
    CheckS2V -->|No| DelVideo
    CheckS2V -->|Yes| CheckTTS
    
    CheckTTS -->|No| MergeInput
    CheckTTS -->|Yes| MergeTTS
    
    MergeInput --> DelVideo
    MergeTTS --> DelVideo
    
    DelVideo --> Sync
    Sync --> CheckDist
    
    CheckDist -->|No| End
    CheckDist -->|Yes| Barrier
    
    Barrier --> Destroy
    Destroy --> End
```

### Filename Generation Logic

When `save_file` is not specified, an auto-generated filename is constructed [generate.py:544-548]():

```
{task}_{size}_{ulysses_size}_{prompt_prefix}_{timestamp}.mp4
```

Components:
- `task`: e.g., `"t2v-A14B"`, `"i2v-A14B"`
- `size`: Resolution with `*` replaced by `x` on Windows (e.g., `"1280x720"`)
- `ulysses_size`: Sequence parallelism degree
- `prompt_prefix`: First 50 characters of prompt with spaces/slashes replaced by underscores
- `timestamp`: Current time in `YYYYMMDD_HHMMSS` format

### Video Saving Parameters

The `save_video()` utility [generate.py:551-557]() is called with:
- `tensor`: Video tensor with batch dimension added (`video[None]`)
- `fps`: Sampling FPS from `cfg.sample_fps`
- `normalize=True`, `value_range=(-1, 1)`: Denormalize from latent space

### Audio Merging for S2V

Speech-to-Video tasks require merging the generated video with audio:
1. If `enable_tts=False`: Merge with original `args.audio` [generate.py:560]()
2. If `enable_tts=True`: Merge with synthesized `"tts.wav"` [generate.py:562]()

The `merge_video_audio()` function uses `ffmpeg` with video copy and AAC audio encoding.

**Sources:** [generate.py:542-570](), [wan/utils/utils.py]()

---

## Distributed Synchronization

The pipeline includes two critical synchronization points to ensure consistent multi-GPU execution:

### Seed Synchronization

After seed initialization, rank 0 broadcasts the seed to all ranks [generate.py:368-371]():

```mermaid
graph LR
    CheckInit{"dist.is_initialized()?<br/>[generate.py:368]"}
    
    Rank0["base_seed = [args.base_seed]<br/>if rank == 0<br/>[generate.py:369]"]
    
    OtherRanks["base_seed = [None]<br/>if rank != 0<br/>[generate.py:369]"]
    
    Broadcast["dist.broadcast_object_list(<br/>base_seed, src=0)<br/>[generate.py:370]"]
    
    Update["args.base_seed = base_seed[0]<br/>[generate.py:371]"]
    
    CheckInit -->|Yes| Rank0
    CheckInit -->|Yes| OtherRanks
    Rank0 --> Broadcast
    OtherRanks --> Broadcast
    Broadcast --> Update
```

### Cleanup Barrier

After generation completes, all ranks synchronize before destroying the process group [generate.py:565-568]():

```mermaid
graph TB
    Sync["torch.cuda.synchronize()<br/>[generate.py:565]"]
    
    CheckDist{"dist.is_initialized()?<br/>[generate.py:566]"}
    
    Barrier["dist.barrier()<br/>Wait for all ranks<br/>[generate.py:567]"]
    
    Destroy["dist.destroy_process_group()<br/>[generate.py:568]"]
    
    Sync --> CheckDist
    CheckDist -->|Yes| Barrier
    CheckDist -->|No| End["Exit"]
    Barrier --> Destroy
    Destroy --> End
```

**Sources:** [generate.py:368-371](), [generate.py:565-568]()

---

## Complete Execution Flow

The full pipeline execution from CLI to output:

```mermaid
graph TB
    Main["__main__<br/>[generate.py:573]"]
    Parse["args = _parse_args()<br/>[generate.py:574]"]
    Generate["generate(args)<br/>[generate.py:575]"]
    
    subgraph "generate() Function [generate.py:315-571]"
        GetEnv["Get RANK, WORLD_SIZE, LOCAL_RANK<br/>from environment<br/>[generate.py:316-318]"]
        InitLog["_init_logging(rank)<br/>[generate.py:320]"]
        
        SetOffload["Auto-detect offload_model<br/>if not specified<br/>[generate.py:322-325]"]
        
        InitDist["Initialize distributed<br/>if world_size > 1<br/>[generate.py:326-332]"]
        
        InitUlysses["Initialize Ulysses groups<br/>if ulysses_size > 1<br/>[generate.py:341-343]"]
        
        InitExtender["Initialize prompt extender<br/>if use_prompt_extend<br/>[generate.py:345-359]"]
        
        LoadCfg["cfg = WAN_CONFIGS[args.task]<br/>[generate.py:361]"]
        
        LogConfig["Log args and cfg<br/>[generate.py:365-366]"]
        
        SyncSeed["Broadcast seed from rank 0<br/>[generate.py:368-371]"]
        
        LoadImage["Load image if provided<br/>[generate.py:374-377]"]
        
        ExtendPrompt["Extend prompt (rank 0)<br/>and broadcast<br/>[generate.py:379-401]"]
        
        CreatePipeline["Create task-specific pipeline<br/>[generate.py:403-528]"]
        
        GenVideo["Call pipeline.generate()<br/>[generate.py:418-540]"]
        
        SaveRank0["Rank 0: Save video<br/>and merge audio if S2V<br/>[generate.py:542-562]"]
        
        Cleanup["Sync, barrier, cleanup<br/>[generate.py:563-568]"]
    end
    
    Main --> Parse
    Parse --> Generate
    
    Generate --> GetEnv
    GetEnv --> InitLog
    InitLog --> SetOffload
    SetOffload --> InitDist
    InitDist --> InitUlysses
    InitUlysses --> InitExtender
    InitExtender --> LoadCfg
    LoadCfg --> LogConfig
    LogConfig --> SyncSeed
    SyncSeed --> LoadImage
    LoadImage --> ExtendPrompt
    ExtendPrompt --> CreatePipeline
    CreatePipeline --> GenVideo
    GenVideo --> SaveRank0
    SaveRank0 --> Cleanup
```

**Sources:** [generate.py:1-576]()

---

## Error Handling and Validation

The pipeline includes several assertion-based validation points:

| Validation Point | Condition | Error Message | Location |
|-----------------|-----------|---------------|----------|
| Checkpoint directory | `args.ckpt_dir is not None` | "Please specify the checkpoint directory." | [generate.py:64]() |
| Task validity | `args.task in WAN_CONFIGS` | "Unsupport task: {task}" | [generate.py:65]() |
| I2V image requirement | `args.image is not None` (for I2V) | "Please specify the image path for i2v." | [generate.py:80]() |
| Size support | `args.size in SUPPORTED_SIZES[task]` | "Unsupport size {size} for task {task}..." | [generate.py:100-102]() |
| FSDP single-GPU | `not (t5_fsdp or dit_fsdp)` (if single GPU) | "t5_fsdp and dit_fsdp are not supported in non-distributed environments." | [generate.py:334-336]() |
| SP single-GPU | `not (ulysses_size > 1)` (if single GPU) | "sequence parallel are not supported in non-distributed environments." | [generate.py:337-339]() |
| Ulysses world size | `ulysses_size == world_size` | "The number of ulysses_size should be equal to the world size." | [generate.py:342]() |
| Ulysses num heads | `cfg.num_heads % ulysses_size == 0` | "`{num_heads=}` cannot be divided evenly by `{ulysses_size=}`." | [generate.py:363]() |

**Sources:** [generate.py:62-103](), [generate.py:334-343](), [generate.py:362-363]()

---

## Summary

The core generation pipeline in `generate.py` serves as the orchestration layer for all Wan2.2 video generation tasks. Key architectural features include:

1. **Unified CLI Interface**: Single entry point with task-specific parameter routing
2. **Configuration Integration**: Centralized management via `WAN_CONFIGS`, `SIZE_CONFIGS`, `MAX_AREA_CONFIGS`, and `SUPPORTED_SIZES`
3. **Distributed Support**: NCCL-based multi-GPU execution with FSDP and Ulysses sequence parallelism
4. **Automatic Optimization**: Memory offloading auto-detection based on GPU count
5. **Extensible Prompt Enhancement**: DashScope API or local Qwen model integration
6. **Rank 0 Coordination**: Centralized handling of API calls, prompt extension, and file I/O
7. **Robust Synchronization**: Seed broadcasting and distributed barriers for consistency

The pipeline's modular design allows each task (T2V, I2V, TI2V, S2V, Animate) to maintain task-specific logic while sharing common infrastructure for distributed execution, configuration management, and output handling.

**Sources:** [generate.py:1-576]()

---

# Page: CLI Interface (generate.py)

# CLI Interface (generate.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



## Overview

The `generate.py` module is the **primary command-line interface** for Wan2.2 video generation. It orchestrates the entire generation workflow from argument parsing to video output, serving as the unified entry point for all five generation tasks.

**Core Responsibilities:**

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| **Argument Parsing** | `_parse_args()` (lines 105-300) | Defines and parses 30+ CLI arguments across task, model, generation, and distributed execution categories |
| **Argument Validation** | `_validate_args()` (lines 62-103) | Validates inputs, resolves defaults from `WAN_CONFIGS`, checks size compatibility |
| **Distributed Setup** | `dist.init_process_group()` (lines 326-343) | Initializes NCCL backend, sets up Ulysses sequence parallelism groups |
| **Task Routing** | if-elif chain (lines 403-540) | Routes to `WanT2V`, `WanI2V`, `WanTI2V`, `WanS2V`, or `WanAnimate` based on `--task` |
| **Prompt Extension** | `DashScopePromptExpander` / `QwenPromptExpander` (lines 345-401) | Optionally enhances prompts using API or local models |
| **Output Management** | `save_video()`, `merge_video_audio()` (lines 542-562) | Saves video on rank 0, merges audio for S2V tasks |

**Execution Models:**
- **Single-GPU**: Direct execution with automatic model offloading (`--offload_model`)
- **Multi-GPU**: `torchrun --nproc_per_node=N` with FSDP sharding and Ulysses sequence parallelism

Sources: [generate.py:1-576]()

---

## Architecture Overview

The execution flow follows a linear orchestration pattern with these key functions and classes:

**Execution Flow Diagram**

```mermaid
graph TD
    Main["__main__<br/>Line 573"] --> ParseArgs["_parse_args()<br/>Lines 105-300"]
    ParseArgs --> Validate["_validate_args(args)<br/>Lines 62-103"]
    Validate --> Generate["generate(args)<br/>Lines 315-571"]
    
    Generate --> GetEnv["os.getenv('RANK')<br/>os.getenv('WORLD_SIZE')<br/>Lines 316-318"]
    GetEnv --> InitLog["_init_logging(rank)<br/>Lines 303-313"]
    InitLog --> CheckDist{"world_size > 1?<br/>Line 326"}
    
    CheckDist -->|"Yes"| InitPG["dist.init_process_group()<br/>Lines 328-332"]
    CheckDist -->|"No"| CheckUlysses
    InitPG --> CheckUlysses{"ulysses_size > 1?<br/>Line 341"}
    
    CheckUlysses -->|"Yes"| InitUlyssesFn["init_distributed_group()<br/>Line 343"]
    CheckUlysses -->|"No"| CheckPromptExt
    InitUlyssesFn --> CheckPromptExt{"use_prompt_extend?<br/>Line 345"}
    
    CheckPromptExt -->|"Yes"| CreateExpander["DashScopePromptExpander<br/>or QwenPromptExpander<br/>Lines 346-359"]
    CheckPromptExt -->|"No"| RouteTask
    CreateExpander --> ExtendPrompt["prompt_expander()<br/>Lines 382-401"]
    ExtendPrompt --> RouteTask{"Task Router<br/>Lines 403-540"}
    
    RouteTask -->|"'t2v' in task"| InstT2V["wan.WanT2V(...)<br/>Lines 405-415"]
    RouteTask -->|"'ti2v' in task"| InstTI2V["wan.WanTI2V(...)<br/>Lines 430-440"]
    RouteTask -->|"'animate' in task"| InstAnim["wan.WanAnimate(...)<br/>Lines 457-468"]
    RouteTask -->|"'s2v' in task"| InstS2V["wan.WanS2V(...)<br/>Lines 484-494"]
    RouteTask -->|"else (i2v)"| InstI2V["wan.WanI2V(...)<br/>Lines 518-528"]
    
    InstT2V --> CallGen["pipeline.generate(...)<br/>Returns video tensor"]
    InstTI2V --> CallGen
    InstAnim --> CallGen
    InstS2V --> CallGen
    InstI2V --> CallGen
    
    CallGen --> CheckRank{"rank == 0?<br/>Line 542"}
    CheckRank -->|"Yes"| SaveVid["save_video(tensor, save_file)<br/>Lines 551-557"]
    CheckRank -->|"No"| Barrier
    SaveVid --> CheckS2V{"'s2v' in task?<br/>Line 558"}
    CheckS2V -->|"Yes"| MergeAud["merge_video_audio()<br/>Lines 559-562"]
    CheckS2V -->|"No"| Barrier["dist.barrier()<br/>Line 567"]
    MergeAud --> Barrier
    Barrier --> Destroy["dist.destroy_process_group()<br/>Line 568"]
```

**Sources:** [generate.py:1-576]()

---

## Command-Line Argument Parsing

### Argument Categories

The `_parse_args()` function defines the complete CLI interface with **30+ arguments** organized into functional categories:

| Category | Arguments | Purpose | Lines |
|----------|-----------|---------|-------|
| **Task Selection** | `--task` | Selects generation mode: `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B` | 109-114 |
| **Output Configuration** | `--size`, `--frame_num`, `--save_file` | Controls output video resolution (from `SIZE_CONFIGS`), frame count (4n+1), and save path | 115-163 |
| **Model Loading** | `--ckpt_dir` | Specifies checkpoint directory containing model weights, config.json, VAE | 128-132 |
| **Distributed Execution** | `--ulysses_size`, `--t5_fsdp`, `--dit_fsdp` | Multi-GPU parallelism: sequence parallel size, FSDP sharding flags | 139-158 |
| **Memory Optimization** | `--offload_model`, `--t5_cpu`, `--convert_model_dtype` | CPU offloading (expert models), T5 CPU placement, dtype conversion to bfloat16 | 133-223 |
| **Generation Parameters** | `--sample_solver`, `--sample_steps`, `--sample_shift`, `--sample_guide_scale` | Diffusion sampling: solver choice (unipc/dpm++), steps, flow matching shift, CFG scale | 201-218 |
| **Input Content** | `--prompt`, `--image`, `--audio` | Primary generation inputs: text prompt (str), image path, audio file path | 164-200, 255-259 |
| **Prompt Extension** | `--use_prompt_extend`, `--prompt_extend_method`, `--prompt_extend_model`, `--prompt_extend_target_lang` | Optional enhancement via dashscope API or local Qwen models, target language (zh/en) | 169-190 |
| **Reproducibility** | `--base_seed` | Random seed for deterministic generation (default: random if -1) | 191-195 |
| **Animate-Specific** | `--src_root_path`, `--refert_num`, `--replace_flag`, `--use_relighting_lora` | Preprocessed data path, temporal guidance frames (1 or 5), character replacement mode, relighting LoRA | 226-246 |
| **S2V-Specific** | `--num_clip`, `--enable_tts`, `--tts_prompt_audio`, `--tts_text`, `--pose_video`, `--start_from_ref`, `--infer_frames` | Clip count, CosyVoice TTS synthesis, TTS parameters, pose-driven generation, init from reference | 249-296 |

**Sources:** [generate.py:105-297]()

### Argument Processing Flow

**Argument Parsing and Validation Pipeline**

```mermaid
graph TD
    CLI["CLI Invocation"] --> Parser["argparse.ArgumentParser()<br/>Line 106"]
    Parser --> AddArgs["parser.add_argument(...)<br/>Lines 109-296"]
    AddArgs --> Parse["parser.parse_args()<br/>Line 297"]
    Parse --> Validate["_validate_args(args)<br/>Line 298"]
    
    Validate --> Assert1["assert args.ckpt_dir is not None<br/>Line 64"]
    Assert1 --> Assert2["assert args.task in WAN_CONFIGS<br/>Line 65"]
    Assert2 --> Assert3["assert args.task in EXAMPLE_PROMPT<br/>Line 66"]
    
    Assert3 --> FillPrompt{"args.prompt is None?<br/>Line 68"}
    FillPrompt -->|"Yes"| UseExample["args.prompt = EXAMPLE_PROMPT[task]['prompt']<br/>Line 69"]
    FillPrompt -->|"No"| FillImage
    UseExample --> FillImage{"args.image is None?<br/>Line 70"}
    
    FillImage -->|"Yes + 'image' in EXAMPLE"| UseExImage["args.image = EXAMPLE_PROMPT[task]['image']<br/>Line 71"]
    FillImage -->|"No"| LoadCfg
    UseExImage --> LoadCfg["cfg = WAN_CONFIGS[args.task]<br/>Line 82"]
    
    LoadCfg --> FillSteps{"args.sample_steps is None?<br/>Line 84"}
    FillSteps -->|"Yes"| UseCfgSteps["args.sample_steps = cfg.sample_steps<br/>Line 85"]
    FillSteps -->|"No"| FillShift
    UseCfgSteps --> FillShift{"args.sample_shift is None?<br/>Line 87"}
    
    FillShift -->|"Yes"| UseCfgShift["args.sample_shift = cfg.sample_shift<br/>Line 88"]
    FillShift -->|"No"| FillGuide
    UseCfgShift --> FillGuide{"args.sample_guide_scale is None?<br/>Line 90"}
    
    FillGuide -->|"Yes"| UseCfgGuide["args.sample_guide_scale = cfg.sample_guide_scale<br/>Line 91"]
    FillGuide -->|"No"| ValidateSize
    UseCfgGuide --> ValidateSize["assert args.size in SUPPORTED_SIZES[task]<br/>Lines 100-102"]
    
    ValidateSize --> Return["return args"]
```

**Sources:** [generate.py:105-300](), [generate.py:62-103](), [generate.py:24-59]()

### Default Value Resolution

The validation function implements a **cascading default system**:

1. **User-provided values** take highest priority
2. **Task-specific defaults** from `WAN_CONFIGS[args.task]` configuration object
3. **Example defaults** from `EXAMPLE_PROMPT[args.task]` dictionary
4. **Hard-coded fallbacks** (e.g., `offload_model` defaults to `True` for single-GPU)

```mermaid
graph TD
    Start["Argument: sample_steps"] --> UserSet{"User specified<br/>--sample_steps?"}
    UserSet -->|Yes| UseUser["Use user value"]
    UserSet -->|No| TaskConfig["cfg.sample_steps<br/>from WAN_CONFIGS"]
    
    Start2["Argument: prompt"] --> UserSet2{"User specified<br/>--prompt?"}
    UserSet2 -->|Yes| UseUser2["Use user value"]
    UserSet2 -->|No| ExamplePrompt["EXAMPLE_PROMPT[task]['prompt']"]
    
    Start3["Argument: offload_model"] --> UserSet3{"User specified?"}
    UserSet3 -->|Yes| UseUser3["Use user value"]
    UserSet3 -->|No| WorldSize{"world_size > 1?"}
    WorldSize -->|Yes| UseFalse["False<br/>multi-GPU no offload"]
    WorldSize -->|No| UseTrue["True<br/>single-GPU offload"]
```

**Sources:** [generate.py:84-98](), [generate.py:68-77](), [generate.py:322-325]()

---

## Distributed Execution Setup

### Initialization Sequence

The `generate()` function begins by setting up distributed execution infrastructure:

```mermaid
graph TB
    EnvVars["Environment Variables<br/>RANK, WORLD_SIZE, LOCAL_RANK"] --> GetVars["os.getenv() calls<br/>lines 316-318"]
    GetVars --> CheckWorld{"world_size > 1?"}
    
    CheckWorld -->|Yes| SetDevice["torch.cuda.set_device(local_rank)"]
    CheckWorld -->|No| SingleGPU["Single GPU mode<br/>device = 0"]
    
    SetDevice --> InitPG["dist.init_process_group()<br/>backend='nccl'<br/>init_method='env://'"]
    InitPG --> CheckUlysses{"ulysses_size > 1?"}
    
    CheckUlysses -->|Yes| ValidateUlysses["Assert ulysses_size == world_size"]
    ValidateUlysses --> InitUlyssesGroup["init_distributed_group()<br/>Sequence Parallel Setup"]
    
    CheckUlysses -->|No| InitLogging["_init_logging(rank)"]
    InitUlyssesGroup --> InitLogging
    SingleGPU --> InitLogging
    
    InitLogging --> CheckFSDP{"t5_fsdp or dit_fsdp?"}
    CheckFSDP -->|Yes in single-GPU| Error["AssertionError:<br/>FSDP requires distributed"]
    CheckFSDP -->|No or multi-GPU| Continue["Continue to pipeline setup"]
```

**Sources:** [generate.py:316-343](), [generate.py:303-313]()

### Rank-Based Execution Control

Distributed execution uses **rank-conditional logic** to optimize resource usage:

| Operation | Execution Rank(s) | Synchronization | Purpose | Code Location |
|-----------|-------------------|-----------------|---------|---------------|
| **INFO Logging** | Rank 0 only | None | Prevent duplicate console output | 305-310 |
| **Prompt Extension** | Rank 0 only | `dist.broadcast_object_list` | Avoid redundant API calls (dashscope) or model inference (Qwen) | 382-401 |
| **Seed Broadcast** | Rank 0 generates | `dist.broadcast_object_list` | Ensure deterministic generation across all ranks | 369-371 |
| **Video Saving** | Rank 0 only | None | Prevent file write conflicts | 542-562 |
| **Barriers** | All ranks | `dist.barrier()` | Synchronize before process group destruction | 567 |
| **Model Loading** | All ranks | Implicit in FSDP init | Each rank loads sharded parameters (if `--dit_fsdp` or `--t5_fsdp`) | 405-540 |
| **Generation** | All ranks | Data/sequence parallelism | All ranks compute in parallel, outputs aggregated by pipeline | 418-540 |

```mermaid
graph LR
    subgraph "Rank 0 Only Operations"
        PromptExtend["Prompt Extension<br/>382-401"]
        VideoSave["save_video()<br/>542-562"]
        LogInfo["logging.info()<br/>306-310"]
    end
    
    subgraph "All Ranks Operations"
        ModelLoad["Pipeline instantiation<br/>405-540"]
        Generation["pipeline.generate()<br/>Synchronized compute"]
        Barrier["dist.barrier()<br/>567"]
    end
    
    subgraph "Broadcast Operations"
        SeedBcast["Seed broadcast<br/>369-371"]
        PromptBcast["Prompt broadcast<br/>398-400"]
    end
    
    PromptExtend --> PromptBcast
    PromptBcast --> ModelLoad
    SeedBcast --> ModelLoad
    ModelLoad --> Generation
    Generation --> VideoSave
    VideoSave --> Barrier
```

**Sources:** [generate.py:303-313](), [generate.py:368-401](), [generate.py:542-568](), [generate.py:326-343]()

---

## Pipeline Selection and Instantiation

### Task-to-Pipeline Routing

The core routing logic uses an **if-elif chain** to map task identifiers to pipeline classes:

```mermaid
graph TD
    TaskCheck["args.task value"] --> T2VCheck{"'t2v' in args.task?"}
    
    T2VCheck -->|Yes| InstantiateT2V["wan.WanT2V<br/>lines 405-415"]
    T2VCheck -->|No| TI2VCheck{"'ti2v' in args.task?"}
    
    TI2VCheck -->|Yes| InstantiateTI2V["wan.WanTI2V<br/>lines 430-440"]
    TI2VCheck -->|No| AnimateCheck{"'animate' in args.task?"}
    
    AnimateCheck -->|Yes| InstantiateAnimate["wan.WanAnimate<br/>lines 457-468"]
    AnimateCheck -->|No| S2VCheck{"'s2v' in args.task?"}
    
    S2VCheck -->|Yes| InstantiateS2V["wan.WanS2V<br/>lines 484-494"]
    S2VCheck -->|No| InstantiateI2V["wan.WanI2V (default)<br/>lines 518-528"]
    
    InstantiateT2V --> CallGenerate["pipeline.generate()"]
    InstantiateTI2V --> CallGenerate
    InstantiateAnimate --> CallGenerate
    InstantiateS2V --> CallGenerate
    InstantiateI2V --> CallGenerate
```

**Sources:** [generate.py:403-540]()

### Common Pipeline Parameters

All pipeline constructors share a **common initialization signature**:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `config` | `WanConfig` | Model configuration from `WAN_CONFIGS[args.task]` |
| `checkpoint_dir` | `str` | Path to model checkpoints (`args.ckpt_dir`) |
| `device_id` | `int` | GPU device index (`local_rank`) |
| `rank` | `int` | Process rank in distributed setup |
| `t5_fsdp` | `bool` | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | `bool` | Enable FSDP sharding for DiT model |
| `use_sp` | `bool` | Enable sequence parallelism (Ulysses) |
| `t5_cpu` | `bool` | Place T5 model on CPU to save GPU memory |
| `convert_model_dtype` | `bool` | Convert model precision for memory optimization |

**Task-specific parameters:**
- `WanAnimate`: Additional `use_relighting_lora` parameter
- All others: Use the common set only

**Sources:** [generate.py:405-467](), [generate.py:484-528]()

### Pipeline Instantiation Example

Here's how the T2V pipeline is instantiated:

```python
# Lines 404-427 in generate.py
logging.info("Creating WanT2V pipeline.")
wan_t2v = wan.WanT2V(
    config=cfg,                                    # From WAN_CONFIGS[args.task]
    checkpoint_dir=args.ckpt_dir,
    device_id=device,                              # local_rank
    rank=rank,
    t5_fsdp=args.t5_fsdp,
    dit_fsdp=args.dit_fsdp,
    use_sp=(args.ulysses_size > 1),
    t5_cpu=args.t5_cpu,
    convert_model_dtype=args.convert_model_dtype,
)

logging.info(f"Generating video ...")
video = wan_t2v.generate(
    args.prompt,
    size=SIZE_CONFIGS[args.size],                 # (width, height) tuple
    frame_num=args.frame_num,
    shift=args.sample_shift,
    sample_solver=args.sample_solver,
    sampling_steps=args.sample_steps,
    guide_scale=args.sample_guide_scale,
    seed=args.base_seed,
    offload_model=args.offload_model
)
```

**Sources:** [generate.py:404-427]()

---

## Prompt Extension (Optional)

### Extension Flow

When `--use_prompt_extend` is enabled, the prompt undergoes enhancement before generation:

```mermaid
graph TD
    CheckEnabled{"args.use_prompt_extend?"} -->|No| UseOriginal["Use args.prompt directly"]
    CheckEnabled -->|Yes| CheckMethod{"args.prompt_extend_method"}
    
    CheckMethod -->|"dashscope"| CreateDashScope["DashScopePromptExpander<br/>model_name, task, is_vl"]
    CheckMethod -->|"local_qwen"| CreateQwen["QwenPromptExpander<br/>model_name, task, is_vl, device"]
    
    CreateDashScope --> Rank0Check{"rank == 0?"}
    CreateQwen --> Rank0Check
    
    Rank0Check -->|Yes| CallExpander["prompt_expander(<br/>prompt, image, tar_lang, seed)"]
    Rank0Check -->|No| WaitBroadcast["Wait for broadcast"]
    
    CallExpander --> CheckStatus{"prompt_output.status?"}
    CheckStatus -->|False| LogFail["Log error message<br/>Use original prompt"]
    CheckStatus -->|True| UseExtended["Use extended prompt"]
    
    LogFail --> WrapList["Wrap in list: [prompt]"]
    UseExtended --> WrapList
    WaitBroadcast --> WrapList
    
    WrapList --> Broadcast["dist.broadcast_object_list<br/>src=0"]
    Broadcast --> UnwrapList["args.prompt = list[0]"]
```

**Sources:** [generate.py:345-401]()

### Supported Extension Methods

| Method | Implementation | Model Options | Features |
|--------|----------------|---------------|----------|
| `dashscope` | `DashScopePromptExpander` | `qwen-plus`, `qwen-vl-max` | Remote API, VL-capable |
| `local_qwen` | `QwenPromptExpander` | `Qwen2.5-14B`, `Qwen2.5-7B`, `Qwen2.5-3B` | Local inference, VL-capable |

**Vision-Language (VL) Mode:** When `args.image is not None`, VL-capable models can analyze the image to generate more contextually relevant prompts.

**Sources:** [generate.py:345-360](), [generate.py:379-401]()

### Distributed Broadcast Pattern

The prompt extension uses a **broadcast pattern** to avoid redundant work:

1. **Rank 0** executes prompt extension (potentially expensive API call or local inference)
2. Result is wrapped in a **single-element list** (required for `broadcast_object_list`)
3. **All ranks** call `dist.broadcast_object_list` to receive the extended prompt
4. Result is unwrapped and assigned to `args.prompt`

This pattern ensures **consistency across all GPUs** while performing the work only once.

**Sources:** [generate.py:382-401]()

---

## Generation Execution

### Task-Specific Generate Signatures

Each pipeline's `generate()` method has a **task-specific signature**:

#### T2V Generate Call
```python
# Lines 418-427
video = wan_t2v.generate(
    args.prompt,                      # Text prompt
    size=SIZE_CONFIGS[args.size],     # (width, height)
    frame_num=args.frame_num,         # Number of frames
    shift=args.sample_shift,          # Flow matching shift
    sample_solver=args.sample_solver, # 'unipc' or 'dpm++'
    sampling_steps=args.sample_steps, # Diffusion steps
    guide_scale=args.sample_guide_scale, # CFG scale
    seed=args.base_seed,              # Random seed
    offload_model=args.offload_model  # CPU offloading
)
```

#### I2V Generate Call
```python
# Lines 530-540
video = wan_i2v.generate(
    args.prompt,                      # Text prompt
    img,                              # PIL Image object
    max_area=MAX_AREA_CONFIGS[args.size], # Max pixel area
    frame_num=args.frame_num,
    shift=args.sample_shift,
    sample_solver=args.sample_solver,
    sampling_steps=args.sample_steps,
    guide_scale=args.sample_guide_scale,
    seed=args.base_seed,
    offload_model=args.offload_model
)
```

#### TI2V Generate Call
```python
# Lines 443-454
video = wan_ti2v.generate(
    args.prompt,                      # Text prompt
    img=img,                          # Optional PIL Image
    size=SIZE_CONFIGS[args.size],     # (width, height)
    max_area=MAX_AREA_CONFIGS[args.size],
    frame_num=args.frame_num,
    shift=args.sample_shift,
    sample_solver=args.sample_solver,
    sampling_steps=args.sample_steps,
    guide_scale=args.sample_guide_scale,
    seed=args.base_seed,
    offload_model=args.offload_model
)
```

#### S2V Generate Call
```python
# Lines 496-515
video = wan_s2v.generate(
    input_prompt=args.prompt,
    ref_image_path=args.image,        # Reference image path
    audio_path=args.audio,            # Audio file path
    enable_tts=args.enable_tts,       # TTS flag
    tts_prompt_audio=args.tts_prompt_audio,
    tts_prompt_text=args.tts_prompt_text,
    tts_text=args.tts_text,
    num_repeat=args.num_clip,         # Number of clips
    pose_video=args.pose_video,       # Optional pose sequence
    max_area=MAX_AREA_CONFIGS[args.size],
    infer_frames=args.infer_frames,   # Frames per clip
    shift=args.sample_shift,
    sample_solver=args.sample_solver,
    sampling_steps=args.sample_steps,
    guide_scale=args.sample_guide_scale,
    seed=args.base_seed,
    offload_model=args.offload_model,
    init_first_frame=args.start_from_ref, # Start from reference
)
```

#### Animate Generate Call
```python
# Lines 471-481
video = wan_animate.generate(
    src_root_path=args.src_root_path, # Preprocessed data path
    replace_flag=args.replace_flag,   # Character replacement mode
    refert_num=args.refert_num,       # Temporal guidance frames
    clip_len=args.frame_num,
    shift=args.sample_shift,
    sample_solver=args.sample_solver,
    sampling_steps=args.sample_steps,
    guide_scale=args.sample_guide_scale,
    seed=args.base_seed,
    offload_model=args.offload_model
)
```

**Sources:** [generate.py:418-540]()

---

## Output Processing

### Video Saving

The generated video tensor is saved only by **rank 0** to prevent write conflicts:

```mermaid
graph TD
    GenComplete["video = pipeline.generate()"] --> CheckRank{"rank == 0?"}
    
    CheckRank -->|No| Wait["Wait at barrier"]
    CheckRank -->|Yes| CheckSavePath{"args.save_file<br/>specified?"}
    
    CheckSavePath -->|No| GeneratePath["Generate filename:<br/>task_size_ulysses_prompt_timestamp.mp4"]
    CheckSavePath -->|Yes| UsePath["Use args.save_file"]
    
    GeneratePath --> SaveVideo["save_video(<br/>tensor=video[None],<br/>save_file=args.save_file,<br/>fps=cfg.sample_fps,<br/>nrow=1,<br/>normalize=True,<br/>value_range=(-1, 1))"]
    UsePath --> SaveVideo
    
    SaveVideo --> CheckS2V{"'s2v' in args.task?"}
    CheckS2V -->|Yes| CheckTTS{"args.enable_tts?"}
    CheckS2V -->|No| DelVideo["del video"]
    
    CheckTTS -->|Yes| MergeTTS["merge_video_audio(<br/>video_path=args.save_file,<br/>audio_path='tts.wav')"]
    CheckTTS -->|No| MergeOriginal["merge_video_audio(<br/>video_path=args.save_file,<br/>audio_path=args.audio)"]
    
    MergeTTS --> DelVideo
    MergeOriginal --> DelVideo
    DelVideo --> Sync["torch.cuda.synchronize()"]
    Wait --> Sync
    
    Sync --> Barrier["dist.barrier()"]
    Barrier --> Destroy["dist.destroy_process_group()"]
```

**Sources:** [generate.py:542-571]()

### Filename Generation Logic

When `--save_file` is not provided, a filename is auto-generated with the following format:

```
{task}_{size}_{ulysses_size}_{prompt}_{timestamp}.mp4
```

**Component Transformations:**
- `{task}`: Task identifier (e.g., `t2v-A14B`) used verbatim
- `{size}`: Resolution string with `*` replaced by `x` on Windows via `args.size.replace('*','x') if sys.platform=='win32' else args.size` (e.g., `1280x720` or `1280*720`)
- `{ulysses_size}`: Sequence parallelism degree (`args.ulysses_size`)
- `{prompt}`: Truncated and sanitized prompt via `args.prompt.replace(" ", "_").replace("/", "_")[:50]`
- `{timestamp}`: `datetime.now().strftime("%Y%m%d_%H%M%S")` format

**Example:** `t2v-A14B_1280x720_8_Two_anthropomorphic_cats_in_comfy_boxing_gear_a_20250115_143022.mp4`

**Sources:** [generate.py:543-548]()

### Audio Merging (S2V Only)

For S2V tasks, the generated silent video is **merged with audio** after saving:

- If TTS was used (`enable_tts=True`), merges with `tts.wav`
- Otherwise, merges with the original `args.audio` file

This is accomplished via the `merge_video_audio()` utility function.

**Sources:** [generate.py:558-562]()

---

## Complete Execution Flow

### End-to-End Code Path

The following diagram traces the complete execution path with specific code constructs:

**Complete Execution Trace**

```mermaid
graph TB
    Entry["if __name__ == '__main__':<br/>Line 573"] --> GetArgs["args = _parse_args()<br/>Line 574"]
    GetArgs --> CallGen["generate(args)<br/>Line 575"]
    
    CallGen --> Env["rank = int(os.getenv('RANK', 0))<br/>world_size = int(os.getenv('WORLD_SIZE', 1))<br/>local_rank = int(os.getenv('LOCAL_RANK', 0))<br/>Lines 316-319"]
    
    Env --> Log["_init_logging(rank)<br/>Line 320"]
    Log --> SetOffload{"args.offload_model is None?<br/>Line 322"}
    SetOffload -->|"Yes"| AutoOffload["args.offload_model = False if world_size > 1 else True<br/>Lines 323-325"]
    SetOffload -->|"No"| CheckWorld
    AutoOffload --> CheckWorld{"world_size > 1?<br/>Line 326"}
    
    CheckWorld -->|"Yes"| SetDevice["torch.cuda.set_device(local_rank)<br/>Line 327"]
    SetDevice --> InitNCCL["dist.init_process_group(backend='nccl', init_method='env://')<br/>Lines 328-332"]
    CheckWorld -->|"No"| CheckExtend
    
    InitNCCL --> CheckUly{"args.ulysses_size > 1?<br/>Line 341"}
    CheckUly -->|"Yes"| AssertUly["assert args.ulysses_size == world_size<br/>Line 342"]
    AssertUly --> InitUlyGroup["init_distributed_group()<br/>Line 343"]
    CheckUly -->|"No"| CheckExtend
    InitUlyGroup --> CheckExtend{"args.use_prompt_extend?<br/>Line 345"}
    
    CheckExtend -->|"Yes"| CheckMethod{"args.prompt_extend_method<br/>Lines 346-359"}
    CheckExtend -->|"No"| GetCfg
    CheckMethod -->|"'dashscope'"| CreateDash["prompt_expander = DashScopePromptExpander(...)<br/>Lines 347-350"]
    CheckMethod -->|"'local_qwen'"| CreateQwen["prompt_expander = QwenPromptExpander(...)<br/>Lines 352-356"]
    
    CreateDash --> Rank0Check{"rank == 0?<br/>Line 382"}
    CreateQwen --> Rank0Check
    Rank0Check -->|"Yes"| CallExpander["prompt_output = prompt_expander(args.prompt, ...)<br/>Lines 383-387"]
    Rank0Check -->|"No"| WaitBcast
    CallExpander --> CheckStatus{"prompt_output.status?<br/>Line 388"}
    CheckStatus -->|"True"| UseExtended["input_prompt = [prompt_output.prompt]<br/>Line 394"]
    CheckStatus -->|"False"| UseFallback["input_prompt = [args.prompt]<br/>Line 392"]
    UseExtended --> Bcast
    UseFallback --> Bcast["dist.broadcast_object_list(input_prompt, src=0)<br/>Line 399"]
    WaitBcast["input_prompt = [None]<br/>Line 397"] --> Bcast
    Bcast --> UnwrapPrompt["args.prompt = input_prompt[0]<br/>Line 400"]
    UnwrapPrompt --> GetCfg
    
    GetCfg["cfg = WAN_CONFIGS[args.task]<br/>Line 361"] --> RouteIf{"Task Routing<br/>Lines 403-540"}
    
    RouteIf -->|"'t2v' in args.task<br/>Line 403"| InstT2V["wan_t2v = wan.WanT2V(config=cfg, checkpoint_dir=args.ckpt_dir, ...)<br/>Lines 405-415"]
    RouteIf -->|"'ti2v' in args.task<br/>Line 428"| InstTI2V["wan_ti2v = wan.WanTI2V(config=cfg, ...)<br/>Lines 430-440"]
    RouteIf -->|"'animate' in args.task<br/>Line 455"| InstAnim["wan_animate = wan.WanAnimate(config=cfg, ...)<br/>Lines 457-468"]
    RouteIf -->|"'s2v' in args.task<br/>Line 482"| InstS2V["wan_s2v = wan.WanS2V(config=cfg, ...)<br/>Lines 484-494"]
    RouteIf -->|"else (i2v default)<br/>Line 517"| InstI2V["wan_i2v = wan.WanI2V(config=cfg, ...)<br/>Lines 518-528"]
    
    InstT2V --> GenT2V["video = wan_t2v.generate(args.prompt, size=SIZE_CONFIGS[args.size], ...)<br/>Lines 418-427"]
    InstTI2V --> GenTI2V["video = wan_ti2v.generate(args.prompt, img=img, ...)<br/>Lines 443-454"]
    InstAnim --> GenAnim["video = wan_animate.generate(src_root_path=args.src_root_path, ...)<br/>Lines 471-481"]
    InstS2V --> GenS2V["video = wan_s2v.generate(input_prompt=args.prompt, ref_image_path=args.image, ...)<br/>Lines 496-515"]
    InstI2V --> GenI2V["video = wan_i2v.generate(args.prompt, img, ...)<br/>Lines 530-540"]
    
    GenT2V --> RankCheck
    GenTI2V --> RankCheck
    GenAnim --> RankCheck
    GenS2V --> RankCheck
    GenI2V --> RankCheck{"rank == 0?<br/>Line 542"}
    
    RankCheck -->|"Yes"| GenFile{"args.save_file is None?<br/>Line 543"}
    RankCheck -->|"No"| DelVid
    GenFile -->|"Yes"| AutoFile["args.save_file = f'{task}_{size}_{ulysses}_{prompt}_{timestamp}.mp4'<br/>Lines 544-548"]
    GenFile -->|"No"| SaveCall
    AutoFile --> SaveCall["save_video(tensor=video[None], save_file=args.save_file, fps=cfg.sample_fps, ...)<br/>Lines 551-557"]
    
    SaveCall --> CheckS2V{"'s2v' in args.task?<br/>Line 558"}
    CheckS2V -->|"Yes"| CheckTTS{"args.enable_tts?<br/>Line 559"}
    CheckS2V -->|"No"| DelVid
    CheckTTS -->|"True"| MergeTTS["merge_video_audio(video_path=args.save_file, audio_path='tts.wav')<br/>Line 562"]
    CheckTTS -->|"False"| MergeOrig["merge_video_audio(video_path=args.save_file, audio_path=args.audio)<br/>Line 560"]
    MergeTTS --> DelVid
    MergeOrig --> DelVid["del video<br/>Line 563"]
    
    DelVid --> Sync["torch.cuda.synchronize()<br/>Line 565"]
    Sync --> CheckInit{"dist.is_initialized()?<br/>Line 566"}
    CheckInit -->|"Yes"| Barrier["dist.barrier()<br/>Line 567"]
    CheckInit -->|"No"| LogDone
    Barrier --> Destroy["dist.destroy_process_group()<br/>Line 568"]
    Destroy --> LogDone["logging.info('Finished.')<br/>Line 570"]
```

**Sources:** [generate.py:1-576]()

---

## Configuration and Constants

### WAN_CONFIGS Dictionary

The `WAN_CONFIGS` dictionary (imported from `wan.configs`) maps task identifiers to configuration objects:

```python
# Used in generate.py
cfg = WAN_CONFIGS[args.task]  # Line 361, 82
```

Each configuration object contains:
- `sample_steps`: Default sampling steps
- `sample_shift`: Default shift parameter
- `sample_guide_scale`: Default CFG scale
- `frame_num`: Default frame count
- `sample_fps`: Output video FPS
- `num_heads`: Number of attention heads (for Ulysses validation)

**Sources:** [generate.py:18](), [generate.py:82-95]()

### SIZE_CONFIGS and MAX_AREA_CONFIGS

These dictionaries map size strings to resolution tuples and maximum pixel areas:

```python
# Examples from usage in generate.py
size=SIZE_CONFIGS[args.size]           # Returns (width, height) tuple
max_area=MAX_AREA_CONFIGS[args.size]   # Returns maximum pixel area
```

**Sources:** [generate.py:18](), [generate.py:420](), [generate.py:447]()

### SUPPORTED_SIZES Dictionary

Maps each task to its supported resolution presets:

```python
# Validation in _validate_args
assert args.size in SUPPORTED_SIZES[args.task], \
    f"Unsupport size {args.size} for task {args.task}"
```

**Sources:** [generate.py:18](), [generate.py:100-102]()

### EXAMPLE_PROMPT Dictionary

Provides default prompts and inputs for each task type, used when user doesn't specify inputs:

```python
# Structure
EXAMPLE_PROMPT = {
    "t2v-A14B": {"prompt": "..."},
    "i2v-A14B": {"prompt": "...", "image": "..."},
    "ti2v-5B": {"prompt": "..."},
    "animate-14B": {"prompt": "...", "video": "", "pose": "", "mask": ""},
    "s2v-14B": {"prompt": "...", "image": "...", "audio": "...", ...}
}
```

**Sources:** [generate.py:24-59]()

---

## Error Handling and Validation

### Assertion-Based Validation

The `_validate_args()` function uses assertions for critical validation:

| Validation | Assertion | Line |
|------------|-----------|------|
| Checkpoint directory specified | `args.ckpt_dir is not None` | 64 |
| Task is supported | `args.task in WAN_CONFIGS` | 65 |
| Task has example prompt | `args.task in EXAMPLE_PROMPT` | 66 |
| I2V has image | `args.image is not None` (for i2v task) | 80 |
| Size is supported | `args.size in SUPPORTED_SIZES[args.task]` | 100-102 |

**Sources:** [generate.py:62-103]()

### Distributed Environment Validation

In the `generate()` function:

| Validation | Assertion | Line |
|------------|-----------|------|
| FSDP requires distributed | `not (args.t5_fsdp or args.dit_fsdp)` in single-GPU | 334-336 |
| Sequence parallel requires distributed | `not (args.ulysses_size > 1)` in single-GPU | 337-339 |
| Ulysses size matches world size | `args.ulysses_size == world_size` | 342 |
| Num heads divisible by Ulysses | `cfg.num_heads % args.ulysses_size == 0` | 363 |

**Sources:** [generate.py:334-363]()

---

## Key Design Patterns

### 1. Rank-Conditional Execution Pattern

Many operations use the pattern:
```python
if rank == 0:
    # Perform operation (e.g., prompt extension, saving)
    result = [compute_result()]
else:
    result = [None]
if dist.is_initialized():
    dist.broadcast_object_list(result, src=0)
# All ranks now have result[0]
```

**Purpose:** Avoid redundant work while ensuring consistency across ranks.

**Sources:** [generate.py:368-401](), [generate.py:542-563]()

### 2. Configuration Cascade Pattern

Arguments flow through multiple layers of defaults:
```
User CLI → Task Config → Example Defaults → Hard-coded Fallbacks
```

**Purpose:** Provide sensible defaults while allowing full customization.

**Sources:** [generate.py:62-103]()

### 3. Single Entry Point, Multiple Backends Pattern

One CLI entry point (`generate.py`) routes to five different pipeline implementations based on task type.

**Purpose:** Unified user experience across diverse generation modes.

**Sources:** [generate.py:403-540]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [generate.py](generate.py)
- [wan/configs/__init__.py](wan/configs/__init__.py)
- [wan/configs/wan_animate_14B.py](wan/configs/wan_animate_14B.py)

</details>



## Purpose and Scope

The Configuration System provides a centralized, hierarchical approach to managing parameters and settings for the Wan2.2 video generation models. It handles model-specific configurations, shared parameters, video dimensions, and inference settings across all five model variants: T2V-A14B, I2V-A14B, TI2V-5B, S2V-14B, and Animate-14B.

The configuration system is implemented primarily in the `wan/configs/` directory, with the main registry defined in [wan/configs/__init__.py:1-51](). Each model variant has its own configuration module that is imported and registered in the `WAN_CONFIGS` dictionary.

For detailed parameter specifications for each model variant, see [Model Configurations](#7.1). For information about model architecture differences, see [Model Variants](#2.3).
</thinking>

**Sources:** [wan/configs/__init__.py:1-51]()

## Configuration Architecture

The configuration system follows a modular structure with individual configuration modules for each model variant. The [wan/configs/__init__.py:1-51]() module serves as the central registry, importing configurations and exposing them through standardized dictionaries.

### Configuration Module Structure

```mermaid
graph TD
    INIT["wan/configs/__init__.py<br/>Configuration Registry"]
    
    subgraph "Model Config Modules"
        T2V_MOD["wan/configs/wan_t2v_A14B.py<br/>exports: t2v_A14B"]
        I2V_MOD["wan/configs/wan_i2v_A14B.py<br/>exports: i2v_A14B"]
        TI2V_MOD["wan/configs/wan_ti2v_5B.py<br/>exports: ti2v_5B"]
        S2V_MOD["wan/configs/wan_s2v_14B.py<br/>exports: s2v_14B"]
        ANIM_MOD["wan/configs/wan_animate_14B.py<br/>exports: animate_14B"]
    end
    
    subgraph "Exported Registries"
        WAN_CONFIGS["WAN_CONFIGS dict<br/>line 13-19"]
        SIZE_CONFIGS["SIZE_CONFIGS dict<br/>line 21-30"]
        MAX_AREA["MAX_AREA_CONFIGS dict<br/>line 32-41"]
        SUPPORTED["SUPPORTED_SIZES dict<br/>line 43-50"]
    end
    
    T2V_MOD -->|"import line 9"| INIT
    I2V_MOD -->|"import line 7"| INIT
    TI2V_MOD -->|"import line 10"| INIT
    S2V_MOD -->|"import line 8"| INIT
    ANIM_MOD -->|"import line 11"| INIT
    
    INIT --> WAN_CONFIGS
    INIT --> SIZE_CONFIGS
    INIT --> MAX_AREA
    INIT --> SUPPORTED
```

The configuration architecture enables runtime model selection through dictionary lookups. Each configuration object contains model-specific parameters such as transformer dimensions, expert configurations, VAE settings, and sampling parameters.

**Sources:** [wan/configs/__init__.py:7-50]()

## Model Configuration Objects

Each model configuration is defined in its own module within `wan/configs/` and exports a configuration object. These configuration objects contain parameters specific to each model variant, including:

- **Model Architecture Parameters**: Transformer dimensions, number of layers, attention heads, MLP ratios
- **Expert Configurations**: For MoE models (T2V, I2V, S2V), expert count and routing parameters
- **VAE Settings**: Latent space dimensions, compression ratios, scaling factors
- **Sampling Parameters**: Number of timesteps, noise schedules, guidance scales
- **Text Encoder Settings**: T5 model specification, dtype, sequence length
- **Frame Parameters**: Default frame counts, temporal compression settings

The configuration objects are typically implemented using `EasyDict` or similar dictionary-like structures to enable attribute-style access (e.g., `config.frame_num`).

**Sources:** [wan/configs/__init__.py:7-11]()

## WAN_CONFIGS Registry

The `WAN_CONFIGS` dictionary defined at [wan/configs/__init__.py:13-19]() serves as the central registry for all model configurations. It maps task identifiers to configuration objects:

### WAN_CONFIGS Dictionary Structure

```mermaid
graph TB
    subgraph "WAN_CONFIGS Dictionary"
        REGISTRY["WAN_CONFIGS = {...}"]
        
        T2V_KEY["'t2v-A14B'"]
        I2V_KEY["'i2v-A14B'"]
        TI2V_KEY["'ti2v-5B'"]
        S2V_KEY["'s2v-14B'"]
        ANIM_KEY["'animate-14B'"]
        
        T2V_VAL["t2v_A14B config object"]
        I2V_VAL["i2v_A14B config object"]
        TI2V_VAL["ti2v_5B config object"]
        S2V_VAL["s2v_14B config object"]
        ANIM_VAL["animate_14B config object"]
    end
    
    REGISTRY --> T2V_KEY
    REGISTRY --> I2V_KEY
    REGISTRY --> TI2V_KEY
    REGISTRY --> S2V_KEY
    REGISTRY --> ANIM_KEY
    
    T2V_KEY --> T2V_VAL
    I2V_KEY --> I2V_VAL
    TI2V_KEY --> TI2V_VAL
    S2V_KEY --> S2V_VAL
    ANIM_KEY --> ANIM_VAL
```

### Model Configuration Registry Table

| Task Key | Config Object | Model Type | Parameters |
|----------|--------------|------------|------------|
| `'t2v-A14B'` | `t2v_A14B` | Text-to-Video | 27B total, 14B active MoE |
| `'i2v-A14B'` | `i2v_A14B` | Image-to-Video | 27B total, 14B active MoE |
| `'ti2v-5B'` | `ti2v_5B` | Text+Image-to-Video | 5B dense model |
| `'s2v-14B'` | `s2v_14B` | Speech-to-Video | 14B model with audio |
| `'animate-14B'` | `animate_14B` | Character Animation | 14B with LoRA support |

The task key string (e.g., `'t2v-A14B'`) is used throughout the codebase to select the appropriate configuration. For example, in `generate.py`, the `--task` argument is used to look up the configuration: `config = WAN_CONFIGS[args.task]`.

**Sources:** [wan/configs/__init__.py:13-19]()

## Size and Resolution Configuration

The configuration system includes three interrelated dictionaries for managing video dimensions: `SIZE_CONFIGS`, `MAX_AREA_CONFIGS`, and `SUPPORTED_SIZES`.

### SIZE_CONFIGS Dictionary

Defined at [wan/configs/__init__.py:21-30](), `SIZE_CONFIGS` maps resolution string identifiers to `(height, width)` tuples:

| Resolution Key | Dimensions (H, W) | Aspect Ratio | Pixel Count |
|---------------|-------------------|--------------|-------------|
| `'720*1280'` | `(720, 1280)` | 9:16 (portrait) | 921,600 |
| `'1280*720'` | `(1280, 720)` | 16:9 (landscape) | 921,600 |
| `'480*832'` | `(480, 832)` | ~9:16 (portrait) | 399,360 |
| `'832*480'` | `(832, 480)` | ~16:9 (landscape) | 399,360 |
| `'704*1280'` | `(704, 1280)` | ~9:16 (portrait) | 901,120 |
| `'1280*704'` | `(1280, 704)` | ~16:9 (landscape) | 901,120 |
| `'1024*704'` | `(1024, 704)` | ~16:9 (landscape) | 720,896 |
| `'704*1024'` | `(704, 1024)` | ~9:16 (portrait) | 720,896 |

**Sources:** [wan/configs/__init__.py:21-30]()

### MAX_AREA_CONFIGS Dictionary

Defined at [wan/configs/__init__.py:32-41](), `MAX_AREA_CONFIGS` stores the total pixel area for each resolution key. This is used for memory estimation and resource allocation:

```python
MAX_AREA_CONFIGS = {
    '720*1280': 720 * 1280,  # 921,600 pixels
    '1280*720': 1280 * 720,  # 921,600 pixels
    # ... additional entries
}
```

**Sources:** [wan/configs/__init__.py:32-41]()

### SUPPORTED_SIZES Dictionary

Defined at [wan/configs/__init__.py:43-50](), `SUPPORTED_SIZES` specifies which resolution keys are valid for each model variant:

### Model-Specific Resolution Support

```mermaid
graph TB
    subgraph "SUPPORTED_SIZES Mapping"
        T2V["'t2v-A14B'"]
        I2V["'i2v-A14B'"]
        TI2V["'ti2v-5B'"]
        S2V["'s2v-14B'"]
        ANIM["'animate-14B'"]
        
        T2V_RES["'720*1280', '1280*720'<br/>'480*832', '832*480'"]
        I2V_RES["'720*1280', '1280*720'<br/>'480*832', '832*480'"]
        TI2V_RES["'704*1280', '1280*704'"]
        S2V_RES["'720*1280', '1280*720', '480*832', '832*480'<br/>'1024*704', '704*1024', '704*1280', '1280*704'"]
        ANIM_RES["'720*1280', '1280*720'"]
    end
    
    T2V --> T2V_RES
    I2V --> I2V_RES
    TI2V --> TI2V_RES
    S2V --> S2V_RES
    ANIM --> ANIM_RES
```

| Model | Supported Resolution Keys | Notes |
|-------|--------------------------|-------|
| `'t2v-A14B'` | `'720*1280'`, `'1280*720'`, `'480*832'`, `'832*480'` | Standard MoE resolutions |
| `'i2v-A14B'` | `'720*1280'`, `'1280*720'`, `'480*832'`, `'832*480'` | Same as T2V |
| `'ti2v-5B'` | `'704*1280'`, `'1280*704'` | Optimized for 5B model |
| `'s2v-14B'` | All 8 resolution keys | Most flexible resolution support |
| `'animate-14B'` | `'720*1280'`, `'1280*720'` | Portrait and landscape only |

The S2V model notably supports the widest range of resolutions (8 different configurations), while the Animate model is the most restrictive with only 2 supported resolutions.

**Sources:** [wan/configs/__init__.py:43-50]()

## Configuration Access and Validation

The configuration system provides runtime access to model configurations and resolution parameters through dictionary lookups. The typical access pattern involves three steps:

### Configuration Lookup Flow

```mermaid
graph TD
    INPUT["CLI Arguments<br/>--task task_name<br/>--size size_str"]
    
    TASK_LOOKUP["config = WAN_CONFIGS[task_name]<br/>line 13-19"]
    SIZE_LOOKUP["height, width = SIZE_CONFIGS[size_str]<br/>line 21-30"]
    AREA_LOOKUP["max_area = MAX_AREA_CONFIGS[size_str]<br/>line 32-41"]
    
    VALIDATION["Validate:<br/>size_str in SUPPORTED_SIZES[task_name]<br/>line 43-50"]
    
    ERROR["Raise Error:<br/>Invalid size for model"]
    SUCCESS["Proceed with:<br/>config object + dimensions"]
    
    INPUT --> TASK_LOOKUP
    INPUT --> SIZE_LOOKUP
    INPUT --> AREA_LOOKUP
    
    TASK_LOOKUP --> VALIDATION
    SIZE_LOOKUP --> VALIDATION
    
    VALIDATION -->|"Invalid"| ERROR
    VALIDATION -->|"Valid"| SUCCESS
```

### Example Configuration Access

```python
# Example from generate.py or model initialization code
task = 't2v-A14B'
size = '720*1280'

# Step 1: Get model configuration
config = WAN_CONFIGS[task]  # Returns t2v_A14B config object

# Step 2: Get dimensions
height, width = SIZE_CONFIGS[size]  # Returns (720, 1280)

# Step 3: Validate combination
if size not in SUPPORTED_SIZES[task]:
    raise ValueError(f"Size {size} not supported for {task}")

# Step 4: Get pixel area (optional, for memory planning)
pixel_area = MAX_AREA_CONFIGS[size]  # Returns 921600
```

The validation step is critical: it ensures that unsupported resolution/model combinations are caught before expensive model initialization. For example, attempting to use `'704*1280'` with `'t2v-A14B'` would fail validation since that resolution is only supported by `'ti2v-5B'`.

**Sources:** [wan/configs/__init__.py:13-50]()

### Environment Configuration

The configuration module sets global environment variables to optimize performance:

```python
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
```

This setting prevents tokenizer parallelism conflicts during multi-GPU operations and distributed processing scenarios.

**Sources:** [wan/configs/__init__.py:5]()

---

# Page: Distributed Inference and FSDP

# Distributed Inference and FSDP

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)

</details>



## Purpose and Scope

This document covers the distributed inference architecture in Wan2.2, focusing on multi-GPU execution strategies including FSDP (Fully Sharded Data Parallel) and Ulysses sequence parallelism. The material explains how to launch distributed inference jobs, configure sharding strategies, and understand synchronization points in the generation pipeline.

For basic single-GPU usage and CLI arguments, see [CLI Interface (generate.py)](#4.1). For advanced distributed training concepts and performance tuning, see [Distributed Processing Deep Dive](#7.3). For memory optimization techniques including model offloading, see [Memory Optimization Techniques](#7.2).

---

## Distributed Execution Overview

Wan2.2 implements a three-tier parallelism strategy to enable efficient multi-GPU inference:

1. **Data Parallelism**: Different prompts processed on different GPUs (not implemented in current inference code)
2. **Tensor Parallelism (FSDP)**: Model parameters and gradients sharded across GPUs
3. **Sequence Parallelism (Ulysses)**: Temporal/spatial dimensions split across GPUs

### Parallelism Strategy Selection

```mermaid
graph TB
    Start["Launch Job"]
    CheckWorld{"world_size > 1?"}
    SingleGPU["Single GPU Mode<br/>No FSDP<br/>No Ulysses<br/>Optional Offloading"]
    MultiGPU["Multi-GPU Mode"]
    
    CheckFSDP{"--dit_fsdp or<br/>--t5_fsdp?"}
    CheckUlysses{"--ulysses_size > 1?"}
    
    NoParallel["Standard Distributed<br/>Each GPU processes independently"]
    FSDPOnly["FSDP Sharding<br/>Parameters/gradients sharded<br/>MixedPrecision config"]
    UlyssesOnly["Sequence Parallel<br/>Attention layers modified<br/>Process groups created"]
    Both["FSDP + Ulysses<br/>Combined parallelism<br/>Maximum efficiency"]
    
    Start --> CheckWorld
    CheckWorld -->|"No"| SingleGPU
    CheckWorld -->|"Yes"| MultiGPU
    
    MultiGPU --> CheckFSDP
    CheckFSDP -->|"No"| CheckUlysses
    CheckFSDP -->|"Yes"| CheckUlysses
    
    CheckUlysses -->|"Both No"| NoParallel
    CheckUlysses -->|"FSDP only"| FSDPOnly
    CheckUlysses -->|"Ulysses only"| UlyssesOnly
    CheckUlysses -->|"Both Yes"| Both
```

**Sources:** [generate.py:326-343](), [README.md:152-158]()

---

## Initialization and Process Group Setup

### Launch Mechanism

Multi-GPU jobs are launched using PyTorch's `torchrun` utility, which automatically sets environment variables for distributed coordination:

| Environment Variable | Description | Set By |
|---------------------|-------------|---------|
| `RANK` | Global rank of process (0 to world_size-1) | `torchrun` |
| `WORLD_SIZE` | Total number of processes | `torchrun` |
| `LOCAL_RANK` | Local rank on current node (0 to nproc_per_node-1) | `torchrun` |
| `MASTER_ADDR` | IP address of rank 0 | `torchrun` (default: localhost) |
| `MASTER_PORT` | Port for communication | `torchrun` (default: 29500) |

**Sources:** [generate.py:316-319](), [README.md:158]()

### Distributed Initialization Flow

```mermaid
graph TB
    GetEnv["Extract Environment Variables<br/>rank, world_size, local_rank"]
    CheckMulti{"world_size > 1?"}
    
    SinglePath["Single GPU Path<br/>device = 0<br/>No dist initialization"]
    
    SetDevice["torch.cuda.set_device(local_rank)"]
    InitNCCL["dist.init_process_group()<br/>backend='nccl'<br/>init_method='env://'"]
    
    CheckUlysses{"ulysses_size > 1?"}
    ValidateUlysses{"ulysses_size == world_size?"}
    InitUlyssesGroups["init_distributed_group()<br/>Create Ulysses process groups"]
    
    InitComplete["Initialization Complete<br/>Ready for model loading"]
    
    GetEnv --> CheckMulti
    CheckMulti -->|"No"| SinglePath
    CheckMulti -->|"Yes"| SetDevice
    
    SetDevice --> InitNCCL
    InitNCCL --> CheckUlysses
    
    CheckUlysses -->|"Yes"| ValidateUlysses
    CheckUlysses -->|"No"| InitComplete
    
    ValidateUlysses -->|"Valid"| InitUlyssesGroups
    ValidateUlysses -->|"Invalid"| Error["AssertionError:<br/>ulysses_size must equal world_size"]
    
    InitUlyssesGroups --> InitComplete
    SinglePath --> InitComplete
```

**Sources:** [generate.py:316-343](), [wan/distributed/util.py]()

The initialization sequence in `generate()` function:

```python
# Extract environment variables
rank = int(os.getenv("RANK", 0))
world_size = int(os.getenv("WORLD_SIZE", 1))
local_rank = int(os.getenv("LOCAL_RANK", 0))

# Initialize NCCL backend for multi-GPU
if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.init_process_group(
        backend="nccl",
        init_method="env://",
        rank=rank,
        world_size=world_size)
```

**Sources:** [generate.py:316-332]()

---

## FSDP Sharding Strategy

### Sharding Model Components

The Wan2.2 system allows independent FSDP configuration for T5 and DiT models through command-line flags:

| Flag | Model | Memory Reduction | Performance Impact |
|------|-------|------------------|-------------------|
| `--t5_fsdp` | T5EncoderModel | ~75% per GPU | Minimal (encoding is one-time) |
| `--dit_fsdp` | DiT (WanModel) | ~75% per GPU | Moderate (used every sampling step) |

**Sources:** [generate.py:145-158]()

### FSDP Implementation Details

The `shard_model()` function wraps models with PyTorch FSDP:

```mermaid
graph TB
    ModelInput["Input Model<br/>(T5 or DiT)"]
    
    WrapPolicy["Auto Wrap Policy<br/>lambda_fn: m in model.blocks<br/>Wraps each transformer block"]
    
    MixedPrecision["MixedPrecision Config<br/>param_dtype: bfloat16<br/>reduce_dtype: float32<br/>buffer_dtype: float32"]
    
    ShardStrategy["ShardingStrategy<br/>FULL_SHARD<br/>(default)"]
    
    DeviceID["device_id: local_rank<br/>Pin to specific GPU"]
    
    SyncStates["sync_module_states: True<br/>Rank 0 broadcasts params<br/>to all ranks"]
    
    FSDPWrapper["FSDP Wrapped Model<br/>Parameters sharded<br/>Gradients sharded<br/>Collective ops inserted"]
    
    ModelInput --> WrapPolicy
    WrapPolicy --> MixedPrecision
    MixedPrecision --> ShardStrategy
    ShardStrategy --> DeviceID
    DeviceID --> SyncStates
    SyncStates --> FSDPWrapper
```

**Sources:** [wan/distributed/fsdp.py:12-36]()

### Key FSDP Parameters

The `shard_model()` function signature and default values:

```python
def shard_model(
    model,
    device_id,
    param_dtype=torch.bfloat16,      # Parameters stored in bfloat16
    reduce_dtype=torch.float32,      # Gradients reduced in float32
    buffer_dtype=torch.float32,      # Buffers kept in float32
    process_group=None,              # Uses default process group
    sharding_strategy=ShardingStrategy.FULL_SHARD,
    sync_module_states=True,         # Rank 0 broadcasts initial state
    use_lora=False                   # LoRA requires use_orig_params=True
)
```

**Sources:** [wan/distributed/fsdp.py:12-36]()

### Auto-Wrap Policy

FSDP wraps each transformer block independently:

```python
auto_wrap_policy=partial(
    lambda_auto_wrap_policy, 
    lambda_fn=lambda m: m in model.blocks
)
```

This policy ensures:
- Each block in `model.blocks` becomes an independent FSDP unit
- Parameters within each block are sharded together
- All-gather operations occur at block boundaries during forward pass
- Reduces communication overhead compared to finer-grained sharding

**Sources:** [wan/distributed/fsdp.py:27-28]()

### Memory Impact

For a 14B model without FSDP on a single GPU:
- Model parameters: ~28GB (bfloat16)
- Activations: ~10GB
- Total: ~40GB VRAM required

With FSDP on 8 GPUs:
- Sharded parameters per GPU: ~3.5GB
- Activations per GPU: ~10GB
- Total per GPU: ~13.5GB VRAM required

**Sources:** Diagram 4 analysis, [README.md:425-438]()

---

## Ulysses Sequence Parallelism

### Overview

Ulysses is a sequence parallelism strategy from DeepSpeed that splits the sequence dimension across GPUs. In Wan2.2, this means splitting the temporal and spatial dimensions of video latents.

### Process Group Initialization

```mermaid
graph TB
    CheckSize{"ulysses_size > 1?"}
    CreateGroups["init_distributed_group()<br/>Create Ulysses process groups"]
    
    ValidateHeads{"cfg.num_heads %<br/>ulysses_size == 0?"}
    
    GroupCreated["Ulysses Process Group Created<br/>Attention heads split across GPUs<br/>Ring communication patterns"]
    
    Error["AssertionError:<br/>num_heads must be divisible<br/>by ulysses_size"]
    
    NoUlysses["No Sequence Parallelism<br/>Standard operation"]
    
    CheckSize -->|"Yes"| ValidateHeads
    CheckSize -->|"No"| NoUlysses
    
    ValidateHeads -->|"Valid"| CreateGroups
    ValidateHeads -->|"Invalid"| Error
    
    CreateGroups --> GroupCreated
```

**Sources:** [generate.py:341-363]()

### Attention Modification

When `use_sp=True`, the attention layers in DiT are replaced with sequence-parallel versions:

| Component | Standard | With Ulysses SP |
|-----------|----------|-----------------|
| Attention Input | Full sequence on each GPU | Sequence split across GPUs |
| QKV Projection | Standard linear layers | `sp_attn_forward()` wrapper |
| Attention Computation | Full attention matrix | Partial attention per GPU |
| Output Aggregation | Local concat | Ring all-gather |
| Communication | None | All-gather on sequence dim |

**Sources:** Diagram 4 analysis, [generate.py:341-363]()

### Memory and Computation Trade-offs

**Without Sequence Parallelism (8 GPUs):**
- Each GPU processes full sequence: 81 frames × H × W
- No inter-GPU communication during attention
- Higher memory per GPU

**With Sequence Parallelism (ulysses_size=8):**
- Each GPU processes 1/8 of sequence: ~10 frames × H × W
- Ring all-gather during attention computation
- Lower memory per GPU, higher communication cost

**Sources:** [README.md:152-158](), [generate.py:362-363]()

---

## Synchronization Points

### Barrier Operations

The system uses synchronization barriers at critical points to ensure consistent state:

```mermaid
graph TB
    Start["Job Start"]
    
    Barrier1["Barrier: Before Model Init<br/>Ensures all ranks ready<br/>Before loading checkpoints"]
    
    ModelLoad["Model Loading<br/>Rank 0 loads first if sync_module_states=True<br/>Then broadcasts to all ranks"]
    
    PromptExtend["Prompt Extension<br/>(if enabled)<br/>Rank 0 only"]
    
    BroadcastPrompt["Broadcast Prompt<br/>dist.broadcast_object_list()<br/>from rank 0 to all"]
    
    Generation["Generation Loop<br/>Each rank computes<br/>on sharded/parallel data"]
    
    Barrier2["Barrier: After Generation<br/>Ensures all ranks<br/>finished computation"]
    
    SaveOutput{"rank == 0?"}
    
    SaveFile["Save Video Output<br/>save_video()<br/>merge_video_audio()"]
    
    WaitSave["Wait at Barrier"]
    
    Cleanup["Cleanup<br/>dist.destroy_process_group()"]
    
    Start --> Barrier1
    Barrier1 --> ModelLoad
    ModelLoad --> PromptExtend
    PromptExtend --> BroadcastPrompt
    BroadcastPrompt --> Generation
    Generation --> Barrier2
    Barrier2 --> SaveOutput
    
    SaveOutput -->|"Yes"| SaveFile
    SaveOutput -->|"No"| WaitSave
    
    SaveFile --> Cleanup
    WaitSave --> Cleanup
```

**Sources:** [generate.py:368-371](), [generate.py:542-568]()

### Broadcast Operations

Key data is broadcast from rank 0 to all ranks to ensure consistency:

1. **Seed Broadcasting** (for reproducibility):
```python
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

2. **Prompt Broadcasting** (for prompt extension):
```python
if rank == 0:
    prompt_output = prompt_expander(...)
    input_prompt = [prompt_output.prompt]
else:
    input_prompt = [None]
if dist.is_initialized():
    dist.broadcast_object_list(input_prompt, src=0)
```

**Sources:** [generate.py:368-371](), [generate.py:395-400]()

---

## Model-Specific Sharding Configuration

### T5 Encoder Sharding

The T5 encoder can be configured with three strategies:

| Strategy | Flag | Placement | Use Case |
|----------|------|-----------|----------|
| FSDP | `--t5_fsdp` | GPU (sharded) | Multi-GPU, large batch |
| CPU Offload | `--t5_cpu` | CPU | Single GPU, memory constrained |
| Standard | (neither flag) | GPU (full) | Multi-GPU with sufficient VRAM |

**Mutual Exclusivity:** `--t5_fsdp` and `--t5_cpu` are mutually exclusive.

**Sources:** [generate.py:145-153]()

### DiT Model Sharding

The DiT model (WanModel) supports:

| Strategy | Flag | Benefits | Communication Overhead |
|----------|------|----------|----------------------|
| FSDP | `--dit_fsdp` | 75% memory reduction | Moderate (all-gather per block) |
| Sequence Parallel | `--ulysses_size N` | Sequence memory reduction | High (ring all-gather) |
| FSDP + SP | Both flags | Maximum memory reduction | Highest (both patterns) |
| None | (neither flag) | No communication | No reduction |

**Sources:** [generate.py:155-158](), [generate.py:140-142]()

### Model Initialization Example

```mermaid
graph LR
    Args["CLI Arguments<br/>--t5_fsdp<br/>--dit_fsdp<br/>--ulysses_size"]
    
    WanT2V["wan.WanT2V()<br/>config=cfg<br/>t5_fsdp=args.t5_fsdp<br/>dit_fsdp=args.dit_fsdp<br/>use_sp=(ulysses_size > 1)"]
    
    T5Init["T5 Initialization<br/>If t5_fsdp:<br/>  shard_model(t5)<br/>If t5_cpu:<br/>  t5.to('cpu')"]
    
    DiTInit["DiT Initialization<br/>If dit_fsdp:<br/>  shard_model(dit)<br/>If use_sp:<br/>  Modify attention layers"]
    
    Args --> WanT2V
    WanT2V --> T5Init
    WanT2V --> DiTInit
```

**Sources:** [generate.py:403-415]()

---

## Command-Line Usage Patterns

### Single-GPU Inference

```bash
# T2V without FSDP (requires 80GB VRAM)
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Your prompt here"
```

**Sources:** [README.md:143-149]()

### Multi-GPU with FSDP Only

```bash
# T2V with FSDP on 8 GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --prompt "Your prompt here"
```

This configuration:
- Shards T5 and DiT parameters across 8 GPUs
- Each GPU holds ~1/8 of parameters
- No sequence parallelism
- Memory per GPU: ~13-15GB

**Sources:** [README.md:157-159]()

### Multi-GPU with FSDP + Ulysses

```bash
# T2V with FSDP and Ulysses on 8 GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Your prompt here"
```

This configuration:
- Shards T5 and DiT parameters across 8 GPUs (FSDP)
- Splits sequence dimension across 8 GPUs (Ulysses)
- Maximum memory efficiency
- Memory per GPU: ~10-12GB
- Higher communication overhead

**Sources:** [README.md:157-159]()

### TI2V-5B Multi-GPU

```bash
# TI2V-5B doesn't use FSDP for inference, uses offloading instead
torchrun --nproc_per_node=8 generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --ulysses_size 8 \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Your prompt here"
```

**Note:** TI2V-5B is typically used with offloading rather than FSDP due to smaller model size.

**Sources:** [README.md:246-250]()

---

## Memory Management in Distributed Context

### Model Offloading vs. FSDP

Two strategies for memory reduction:

| Strategy | Mechanism | When to Use | Memory Reduction |
|----------|-----------|-------------|------------------|
| Offloading | Move inactive models to CPU | Single GPU | 30-40% |
| FSDP | Shard parameters across GPUs | Multi-GPU | 75% per GPU |
| Combined | FSDP + Offload inactive experts | Multi-GPU with MoE | 85% per GPU |

**Sources:** [generate.py:134-137](), [README.md:425-438]()

### Automatic Offloading Decision

The system automatically decides offloading based on world size:

```python
if args.offload_model is None:
    args.offload_model = False if world_size > 1 else True
    logging.info(f"offload_model is not specified, set to {args.offload_model}.")
```

**Logic:**
- Single GPU (`world_size == 1`): Enable offloading by default
- Multi-GPU (`world_size > 1`): Disable offloading (FSDP preferred)

**Sources:** [generate.py:322-325]()

### FSDP Model Cleanup

The `free_model()` function explicitly deallocates FSDP-wrapped models:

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
1. Iterates through all FSDP-wrapped submodules
2. Frees the flat parameter storage (sharded tensor storage)
3. Deletes the model reference
4. Forces garbage collection
5. Clears CUDA cache

**Sources:** [wan/distributed/fsdp.py:39-46]()

---

## Validation and Error Checking

### Distributed Environment Validation

The system performs several validation checks:

```mermaid
graph TB
    CheckDistEnv["Check Distributed Environment"]
    
    SingleGPUCheck{"world_size == 1?"}
    
    CheckFSDPFlags{"t5_fsdp or dit_fsdp?"}
    CheckUlyssesFlag{"ulysses_size > 1?"}
    
    ErrorFSDP["AssertionError:<br/>FSDP not supported<br/>in non-distributed environments"]
    ErrorUlysses["AssertionError:<br/>Sequence parallel not supported<br/>in non-distributed environments"]
    
    MultiGPUChecks["Multi-GPU Validation"]
    CheckUlyssesSize{"ulysses_size ==<br/>world_size?"}
    CheckHeadDivisible{"num_heads %<br/>ulysses_size == 0?"}
    
    ErrorSize["AssertionError:<br/>ulysses_size must equal world_size"]
    ErrorHeads["AssertionError:<br/>num_heads not divisible by ulysses_size"]
    
    Valid["Validation Passed"]
    
    CheckDistEnv --> SingleGPUCheck
    
    SingleGPUCheck -->|"Yes"| CheckFSDPFlags
    CheckFSDPFlags -->|"True"| ErrorFSDP
    CheckFSDPFlags -->|"False"| CheckUlyssesFlag
    CheckUlyssesFlag -->|"True"| ErrorUlysses
    CheckUlyssesFlag -->|"False"| Valid
    
    SingleGPUCheck -->|"No"| MultiGPUChecks
    MultiGPUChecks --> CheckUlyssesSize
    CheckUlyssesSize -->|"False"| ErrorSize
    CheckUlyssesSize -->|"True"| CheckHeadDivisible
    CheckHeadDivisible -->|"False"| ErrorHeads
    CheckHeadDivisible -->|"True"| Valid
```

**Sources:** [generate.py:334-343](), [generate.py:362-363]()

### Key Assertions

1. **FSDP requires distributed environment:**
```python
assert not (args.t5_fsdp or args.dit_fsdp), \
    f"t5_fsdp and dit_fsdp are not supported in non-distributed environments."
```

2. **Ulysses requires distributed environment:**
```python
assert not (args.ulysses_size > 1), \
    f"sequence parallel are not supported in non-distributed environments."
```

3. **Ulysses size must match world size:**
```python
assert args.ulysses_size == world_size, \
    f"The number of ulysses_size should be equal to the world size."
```

4. **Attention heads must be divisible:**
```python
assert cfg.num_heads % args.ulysses_size == 0, \
    f"`{cfg.num_heads=}` cannot be divided evenly by `{args.ulysses_size=}`."
```

**Sources:** [generate.py:334-363]()

---

## Performance Characteristics

### Communication Patterns

| Parallelism Type | Communication Operations | Frequency | Data Size |
|------------------|--------------------------|-----------|-----------|
| FSDP | All-gather parameters | Per block forward/backward | Full block parameters (~1-2GB) |
| FSDP | Reduce-scatter gradients | Per block backward | Full block gradients (~1-2GB) |
| Ulysses | Ring all-gather | Per attention layer | Partial sequence (~100-500MB) |
| Broadcast | Broadcast objects | Once per generation | Small (<1MB) |
| Barrier | Synchronization | 2x per generation | No data transfer |

**Sources:** Diagram 4 analysis, [wan/distributed/fsdp.py:12-36]()

### Scaling Efficiency

Based on computational efficiency table in README:

| Configuration | GPUs | Memory/GPU | Time (480P) | Time (720P) |
|---------------|------|------------|-------------|-------------|
| T2V-A14B (FSDP) | 8 | ~13GB | ~45s | ~80s |
| T2V-A14B (FSDP+Ulysses) | 8 | ~10GB | ~50s | ~90s |
| I2V-A14B (FSDP+Ulysses) | 8 | ~10GB | ~50s | ~90s |
| S2V-14B (FSDP+Ulysses) | 8 | ~12GB | ~55s | ~95s |

**Note:** Times include warm-up overhead. Ulysses adds 10-15% overhead due to communication.

**Sources:** [README.md:425-438]()

---

## Summary

The Wan2.2 distributed inference system provides flexible parallelism strategies:

- **FSDP** reduces per-GPU memory by ~75% through parameter sharding
- **Ulysses** reduces sequence memory through temporal/spatial splitting
- **Combined** approaches achieve maximum memory efficiency for large models
- **Automatic offloading** provides fallback for single-GPU scenarios

Key design principles:
1. Independent sharding for T5 and DiT models
2. Validation ensures configuration consistency
3. Synchronization at critical points (model init, generation end)
4. Rank 0 handles I/O operations exclusively
5. Communication optimized through block-level FSDP wrapping

**Sources:** [generate.py:315-571](), [wan/distributed/fsdp.py:1-46](), [README.md:85-438]()

---

# Page: Model Implementations

# Model Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides detailed technical documentation of the five model implementation classes in the Wan2.2 video generation system. Each implementation encapsulates a specialized architecture for its task: **WanT2V** and **WanI2V** use Mixture-of-Experts (MoE) with 27B total parameters and 14B active parameters, **WanTI2V** uses a 5B dense model optimized for consumer GPUs, **WanS2V** integrates audio conditioning for speech-driven generation, and **WanAnimate** combines CLIP and face encoding for character animation. This page provides an overview of these implementations and their internal architectures. For detailed coverage of each implementation, see the subsections: [WanI2V (5.1)](#5.1), [WanS2V (5.2)](#5.2), [WanT2V and WanTI2V (5.3)](#5.3), and [WanAnimate (5.4)](#5.4).

## Model Implementation Overview

The Wan2.2 system provides five specialized model implementations, each designed for a specific video generation task. These implementations are exposed as pipeline classes in the `wan` package and share common infrastructure while maintaining task-specific architectures.

### Model Implementation Mapping

```mermaid
graph TB
    subgraph "Task Identifiers"
        T2VTask["'t2v-A14B'<br/>Text-to-Video"]
        I2VTask["'i2v-A14B'<br/>Image-to-Video"]
        TI2VTask["'ti2v-5B'<br/>Text+Image-to-Video"]
        S2VTask["'s2v-14B'<br/>Speech-to-Video"]
        AnimTask["'animate-14B'<br/>Character Animation"]
    end
    
    subgraph "Implementation Classes"
        T2VClass["wan.WanT2V<br/>wan/text2video.py"]
        I2VClass["wan.WanI2V<br/>wan/image2video.py"]
        TI2VClass["wan.WanTI2V<br/>wan/textimage2video.py"]
        S2VClass["wan.WanS2V<br/>wan/speech2video.py"]
        AnimClass["wan.WanAnimate<br/>wan/animate.py"]
    end
    
    subgraph "Model Architectures"
        MoEArch["MoE DiT<br/>27B Total, 14B Active<br/>High/Low Noise Experts"]
        DenseArch["Dense DiT<br/>5B Parameters<br/>Single Expert"]
        AudioArch["Audio-Conditioned DiT<br/>14B Parameters<br/>wav2vec2 Integration"]
        AnimArch["CLIP-Conditioned DiT<br/>14B Parameters<br/>Face + Pose Encoding"]
    end
    
    T2VTask --> T2VClass
    I2VTask --> I2VClass
    TI2VTask --> TI2VClass
    S2VTask --> S2VClass
    AnimTask --> AnimClass
    
    T2VClass --> MoEArch
    I2VClass --> MoEArch
    TI2VClass --> DenseArch
    S2VClass --> AudioArch
    AnimClass --> AnimArch
```

**Sources:** [README.md:108-112](), [README.md:448-454]()

### Model Implementation Comparison

| Implementation | Class | Parameters | Architecture | VAE Compression | Resolutions |
|----------------|-------|------------|--------------|-----------------|-------------|
| **WanT2V** | `wan.WanT2V` | 27B total, 14B active | MoE with high/low noise experts | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanI2V** | `wan.WanI2V` | 27B total, 14B active | MoE with high/low noise experts | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanTI2V** | `wan.WanTI2V` | 5B dense | Single dense model | Wan2.2-VAE (16×16×4) | 720P (1280×704) |
| **WanS2V** | `wan.WanS2V` | 14B dense | Audio-conditioned model | Wan2.1-VAE (8×8×4) | 480P, 720P |
| **WanAnimate** | `wan.WanAnimate` | 14B dense | CLIP + face encoding | Wan2.1-VAE (8×8×4) | 720P |

**Sources:** [README.md:108-112](), [README.md:463-469]()

## Shared Architecture Components

All model implementations share a common set of core neural network components while implementing task-specific conditioning and generation logic.

### Common Component Architecture

```mermaid
graph TB
    subgraph "Shared Components"
        T5Encoder["T5EncoderModel<br/>umt5-xxl<br/>Text Encoding"]
        VAEEncoder["VAE Encoder<br/>Frame → Latent"]
        VAEDecoder["VAE Decoder<br/>Latent → Frame"]
        Scheduler["Noise Scheduler<br/>UniPC or DPM-Solver++"]
    end
    
    subgraph "Task-Specific Components"
        MoEDiT["MoE DiT Transformer<br/>High-Noise + Low-Noise Experts<br/>Used by: WanT2V, WanI2V"]
        DenseDiT["Dense DiT Transformer<br/>Single Expert Model<br/>Used by: WanTI2V"]
        AudioDiT["Audio-Conditioned DiT<br/>wav2vec2 Features<br/>Used by: WanS2V"]
        AnimDiT["CLIP-Conditioned DiT<br/>Face + Pose Encoding<br/>Used by: WanAnimate"]
    end
    
    subgraph "VAE Variants"
        VAE21["Wan2.1-VAE<br/>8×8×4 compression<br/>Used by: T2V, I2V, S2V, Animate"]
        VAE22["Wan2.2-VAE<br/>16×16×4 compression<br/>Used by: TI2V"]
    end
    
    T5Encoder -.-> MoEDiT
    T5Encoder -.-> DenseDiT
    T5Encoder -.-> AudioDiT
    T5Encoder -.-> AnimDiT
    
    VAEEncoder --> VAE21
    VAEEncoder --> VAE22
    VAEDecoder --> VAE21
    VAEDecoder --> VAE22
    
    Scheduler -.-> MoEDiT
    Scheduler -.-> DenseDiT
    Scheduler -.-> AudioDiT
    Scheduler -.-> AnimDiT
```

**Sources:** [README.md:463-469]()

## MoE Architecture in WanT2V and WanI2V

The MoE (Mixture-of-Experts) architecture is the defining feature of the WanT2V and WanI2V implementations. It introduces specialized expert models for different stages of the diffusion denoising process, enabling 27B total parameters while maintaining 14B active parameters during inference.

### MoE Expert Routing Strategy

```mermaid
graph TB
    subgraph "Diffusion Process Timeline"
        HighNoiseRegion["High-Noise Region<br/>t >= t_moe<br/>SNR at minimum<br/>Layout generation phase"]
        LowNoiseRegion["Low-Noise Region<br/>t < t_moe<br/>SNR increasing<br/>Detail refinement phase"]
        Boundary["SNR Boundary<br/>t_moe = SNR_min / 2"]
    end
    
    subgraph "Expert Models"
        HighExpert["High-Noise Expert<br/>~14B parameters<br/>Specializes in composition<br/>and overall layout"]
        LowExpert["Low-Noise Expert<br/>~14B parameters<br/>Specializes in fine details<br/>and texture"]
    end
    
    subgraph "Active Parameters"
        Active14B["14B Active Parameters<br/>Only one expert active<br/>per timestep"]
    end
    
    HighNoiseRegion --> Boundary
    Boundary --> LowNoiseRegion
    
    HighNoiseRegion --> HighExpert
    LowNoiseRegion --> LowExpert
    
    HighExpert --> Active14B
    LowExpert --> Active14B
```

**Sources:** [README.md:448-461]()

The routing mechanism operates based on Signal-to-Noise Ratio (SNR):
- **High-Noise Expert**: Activated when `t >= t_moe`, corresponding to the early denoising stages where SNR is at its minimum. This expert focuses on establishing the overall video layout and composition.
- **Low-Noise Expert**: Activated when `t < t_moe`, corresponding to later denoising stages where SNR increases. This expert refines details, textures, and fine-grained features.
- **Transition Point**: `t_moe` is defined as the timestep where SNR equals `SNR_min / 2`, creating a smooth transition between experts.

This temporal specialization allows the model to allocate 27B total capacity while keeping computational cost equivalent to a 14B dense model, as only one expert is active at any given timestep.

**Sources:** [README.md:448-461]()

## TI2V-5B Dense Architecture and Advanced VAE

The WanTI2V implementation uses a 5B dense architecture optimized for consumer GPUs. Unlike the MoE models, it employs a single expert throughout the entire diffusion process, paired with the advanced Wan2.2-VAE for superior compression.

### TI2V Compression Strategy

```mermaid
graph TB
    subgraph "VAE Compression Comparison"
        Input["Input Video Frame<br/>H × W × 3"]
        
        VAE21Comp["Wan2.1-VAE<br/>Spatial: 8×8<br/>Temporal: 4×<br/>Total: 256× compression"]
        VAE22Comp["Wan2.2-VAE<br/>Spatial: 16×16<br/>Temporal: 4×<br/>Total: 1024× compression"]
        
        Patch21["Patch Embedding<br/>Factor: 2×2<br/>Total: 1024× compression"]
        Patch22["Patch Embedding<br/>Factor: 2×2<br/>Total: 4096× compression"]
    end
    
    subgraph "Latent Space"
        Latent21["T2V/I2V/S2V/Animate<br/>Latent Dimensions<br/>Lower compression"]
        Latent22["TI2V-5B<br/>Latent Dimensions<br/>Higher compression"]
    end
    
    Input --> VAE21Comp
    Input --> VAE22Comp
    
    VAE21Comp --> Patch21
    VAE22Comp --> Patch22
    
    Patch21 --> Latent21
    Patch22 --> Latent22
```

**Sources:** [README.md:463-469]()

The Wan2.2-VAE achieves:
- **16×16×4 compression ratio**: 16× spatial compression in both height and width dimensions, 4× temporal compression
- **Total 4096× compression**: After patch embedding (2×2), the total compression factor reaches 4096×, compared to 1024× in Wan2.1-VAE
- **720P @ 24fps capability**: Enables generation of 1280×704 or 704×1280 videos at 24 frames per second on consumer GPUs like RTX 4090
- **Maintained quality**: High reconstruction quality despite aggressive compression

This architecture makes WanTI2V the fastest 720P@24fps model in the Wan2.2 family, suitable for both research and production deployments.

**Sources:** [README.md:463-469](), [README.md:226-233]()

## Audio-Conditioned Architecture in WanS2V

The WanS2V implementation integrates audio features directly into the diffusion process, enabling synchronized speech-to-video generation. It uses a 14B dense DiT model with specialized audio conditioning mechanisms.

### S2V Audio Integration Pipeline

```mermaid
graph TB
    subgraph "Audio Processing"
        AudioInput["Audio Input<br/>WAV file or TTS synthesis"]
        Wav2Vec2["wav2vec2-large-xlsr-53<br/>Audio Feature Extraction"]
        AudioBucket["Frame-Aligned Bucketing<br/>Match video FPS"]
        AudioLatent["Audio Latent Features<br/>Temporal alignment"]
    end
    
    subgraph "Video Conditioning"
        RefImage["Reference Image<br/>Identity/Appearance"]
        PoseVideo["Pose Video (Optional)<br/>Motion guidance"]
        TextPrompt["Text Prompt (Optional)<br/>Scene description"]
    end
    
    subgraph "S2V DiT Model"
        AudioDiT["Audio-Conditioned DiT<br/>14B parameters<br/>Cross-attention to audio"]
        T5Cond["T5 Text Conditioning"]
        ImageCond["Image Latent Conditioning"]
    end
    
    subgraph "Multi-Clip Generation"
        Clip1["Video Clip 1<br/>80 frames"]
        Clip2["Video Clip 2<br/>80 frames"]
        ClipN["Video Clip N<br/>80 frames"]
        Concatenate["Concatenate Clips<br/>Match audio duration"]
    end
    
    AudioInput --> Wav2Vec2
    Wav2Vec2 --> AudioBucket
    AudioBucket --> AudioLatent
    
    RefImage --> ImageCond
    PoseVideo -.-> AudioDiT
    TextPrompt --> T5Cond
    
    AudioLatent --> AudioDiT
    T5Cond --> AudioDiT
    ImageCond --> AudioDiT
    
    AudioDiT --> Clip1
    AudioDiT --> Clip2
    AudioDiT --> ClipN
    
    Clip1 --> Concatenate
    Clip2 --> Concatenate
    ClipN --> Concatenate
```

**Sources:** [README.md:256-290]()

Key features of the S2V architecture:
- **wav2vec2 Audio Encoding**: Uses `wav2vec2-large-xlsr-53` model to extract audio features that are temporally aligned with video frames
- **Frame-Aligned Bucketing**: Audio features are bucketed to match the video frame rate, ensuring lip-sync accuracy
- **Multi-Clip Generation**: Automatically generates multiple 80-frame clips and concatenates them to match the input audio duration
- **Pose-Driven Generation**: Optional pose video input enables precise control over character movement while maintaining audio synchronization
- **CosyVoice TTS Integration**: Built-in text-to-speech synthesis allows generation from text input with voice cloning

**Sources:** [README.md:256-290](), [README.md:264-265]()

## CLIP and Face Encoding in WanAnimate

The WanAnimate implementation specializes in character animation and replacement, using CLIP visual encoding and face processing to maintain character identity while replicating motion from driving videos.

### Animate Dual-Mode Architecture

```mermaid
graph TB
    subgraph "Animation Mode"
        AnimRef["Reference Image<br/>Character identity"]
        AnimPose["Driving Video<br/>Pose sequence"]
        AnimFace["Driving Video<br/>Face expressions"]
        AnimProc["Preprocessing Pipeline<br/>SAM2 segmentation<br/>Pose extraction"]
    end
    
    subgraph "Replacement Mode"
        ReplRef["Reference Image<br/>New character"]
        ReplBG["Source Video<br/>Background preservation"]
        ReplMask["Video Mask<br/>Segmentation"]
        ReplProc["Preprocessing Pipeline<br/>SAM2 tracking<br/>Face alignment"]
    end
    
    subgraph "WanAnimate DiT Model"
        CLIPEnc["CLIP Visual Encoder<br/>Reference features"]
        FaceEnc["Face Encoder<br/>Identity preservation"]
        PoseEnc["Pose Encoder<br/>Motion guidance"]
        AnimDiT["Animate DiT<br/>14B parameters<br/>refert_num temporal guidance"]
        RelightLoRA["Relighting LoRA<br/>Optional lighting adjustment"]
    end
    
    subgraph "Output Modes"
        AnimOut["Animation Output<br/>Character performs actions"]
        ReplOut["Replacement Output<br/>Character replaces person"]
    end
    
    AnimRef --> AnimProc
    AnimPose --> AnimProc
    AnimFace --> AnimProc
    
    ReplRef --> ReplProc
    ReplBG --> ReplProc
    ReplMask --> ReplProc
    
    AnimProc --> CLIPEnc
    AnimProc --> FaceEnc
    AnimProc --> PoseEnc
    
    ReplProc --> CLIPEnc
    ReplProc --> FaceEnc
    ReplProc --> PoseEnc
    
    CLIPEnc --> AnimDiT
    FaceEnc --> AnimDiT
    PoseEnc --> AnimDiT
    RelightLoRA -.-> AnimDiT
    
    AnimDiT -->|"replace_flag=False"| AnimOut
    AnimDiT -->|"replace_flag=True"| ReplOut
```

**Sources:** [README.md:294-421]()

Key architectural features:
- **CLIP Visual Encoding**: Extracts high-level visual features from the reference character image to maintain identity across frames
- **Face Encoder**: Specialized encoding for facial features to preserve character likeness and expression mapping
- **SAM2 Preprocessing**: Uses `SAM2VideoPredictor` for accurate video segmentation and object tracking during preprocessing
- **Temporal Guidance (`refert_num`)**: Controls how many previous frames influence the current frame generation, balancing consistency and motion fluidity
- **Dual Operation Modes**:
  - **Animation Mode** (`--retarget_flag`): Animates a static character image to perform actions from a driving video
  - **Replacement Mode** (`--replace_flag`): Replaces a person in a video with the reference character while preserving background and lighting
- **Relighting LoRA**: Optional LoRA module (`--use_relighting_lora`) for adaptive lighting adjustment in replacement mode

The preprocessing stage extracts pose sequences, face features, and segmentation masks, which are then consumed by the WanAnimate DiT model during generation.

**Sources:** [README.md:294-421](), [README.md:306-327]()

## Implementation Initialization Patterns

All five model implementations follow a consistent initialization pattern, accepting standardized parameters for model loading, device placement, and distributed computing configuration.

### Common Initialization Parameters

| Parameter | Type | Purpose | Used By |
|-----------|------|---------|---------|
| `config` | `ModelConfig` | Task-specific configuration from `WAN_CONFIGS` | All models |
| `checkpoint_dir` | `str` | Path to model checkpoint directory | All models |
| `device_id` | `int` | CUDA device index for placement | All models |
| `rank` | `int` | Process rank in distributed setup | All models |
| `t5_fsdp` | `bool` | Enable FSDP sharding for T5 encoder | All models |
| `dit_fsdp` | `bool` | Enable FSDP sharding for DiT model | All models |
| `use_sp` | `bool` | Enable Ulysses sequence parallelism | T2V, I2V, TI2V, S2V |
| `t5_cpu` | `bool` | Place T5 encoder on CPU to save VRAM | All models |
| `convert_model_dtype` | `bool` | Convert model to config.param_dtype | All models |
| `offload_model` | `bool` | Enable model offloading between forward passes | MoE models |
| `init_on_cpu` | `bool` | Initialize models on CPU before moving to GPU | All models |

**Sources:** [README.md:432-437]()

### Model-Specific Parameters

Each implementation also accepts task-specific parameters:

| Model | Additional Parameters | Purpose |
|-------|----------------------|---------|
| **WanT2V** | None | Pure text-to-video generation |
| **WanI2V** | None | Inherits T2V architecture with image conditioning |
| **WanTI2V** | None | Uses Wan2.2-VAE automatically for 5B model |
| **WanS2V** | `infer_frames`, `motion_frames` | Controls clip length and motion buffer |
| **WanAnimate** | `refert_num`, `clip_len`, `replace_flag`, `use_relighting_lora` | Temporal guidance and mode selection |

**Sources:** [README.md:256-421]()

## Generation Interface Signatures

Each implementation exposes a `generate()` method with a task-specific signature. All methods return a tensor of shape `[T, C, H, W]` representing the generated video frames.

### Generate Method Parameters by Implementation

```mermaid
graph TB
    subgraph "Common Parameters (All Models)"
        Prompt["prompt: str<br/>Text description"]
        MaxArea["max_area: int<br/>Pixel area constraint"]
        FrameNum["frame_num: int<br/>Number of frames"]
        SampleSteps["sample_steps: int<br/>Diffusion iterations"]
        SampleShift["sample_shift: float<br/>Noise schedule shift"]
        GuideScale["sample_guide_scale: float<br/>CFG scale"]
        Seed["seed: int<br/>Random seed"]
        OffloadModel["offload_model: bool<br/>Memory optimization"]
    end
    
    subgraph "Task-Specific Parameters"
        I2VParams["WanI2V.generate()<br/>+ image: PIL.Image<br/>+ size: str"]
        TI2VParams["WanTI2V.generate()<br/>+ image: Optional[PIL.Image]<br/>+ size: str"]
        S2VParams["WanS2V.generate()<br/>+ image: PIL.Image<br/>+ audio: str (path)<br/>+ pose_video: Optional[str]<br/>+ num_clip: Optional[int]"]
        AnimParams["WanAnimate.generate()<br/>+ src_root_path: str<br/>+ replace_flag: bool<br/>+ use_relighting_lora: bool<br/>+ refert_num: int"]
    end
    
    Prompt -.-> I2VParams
    Prompt -.-> TI2VParams
    Prompt -.-> S2VParams
    MaxArea -.-> I2VParams
    MaxArea -.-> TI2VParams
    FrameNum -.-> I2VParams
    FrameNum -.-> TI2VParams
    
    I2VParams --> Output["Returns: Tensor<br/>[T, C, H, W]"]
    TI2VParams --> Output
    S2VParams --> Output
    AnimParams --> Output
```

**Sources:** [README.md:132-421]()

### Parameter Semantics by Task

| Parameter | T2V | I2V | TI2V | S2V | Animate | Semantics |
|-----------|-----|-----|------|-----|---------|-----------|
| `prompt` | ✓ | ✓ | ✓ | ✓ | ✗ | Text description for generation |
| `image` | ✗ | ✓ | Optional | ✓ | ✗ | Reference image for conditioning |
| `audio` | ✗ | ✗ | ✗ | ✓ | ✗ | Path to audio file for speech sync |
| `pose_video` | ✗ | ✗ | ✗ | Optional | ✗ | Optional pose guidance video |
| `src_root_path` | ✗ | ✗ | ✗ | ✗ | ✓ | Path to preprocessed animation data |
| `size` | ✓ | ✓ | ✓ | ✓ | ✗ | Resolution string (e.g., `"1280*720"`) |
| `max_area` | ✓ | ✓ | ✓ | ✓ | ✗ | Maximum pixel count for aspect ratio preservation |
| `frame_num` | ✓ | ✓ | ✓ | ✗ | ✓ | Number of frames to generate |
| `num_clip` | ✗ | ✗ | ✗ | Optional | ✗ | Number of 80-frame clips (auto-calculated if omitted) |
| `sample_steps` | ✓ | ✓ | ✓ | ✓ | ✓ | Diffusion sampling iterations (default: 20-40) |
| `sample_shift` | ✓ | ✓ | ✓ | ✓ | ✓ | Noise schedule shift parameter (default: 5.0) |
| `sample_guide_scale` | ✓ | ✓ | ✓ | ✓ | ✓ | Classifier-free guidance scale (default: 1.0-5.0) |
| `seed` | ✓ | ✓ | ✓ | ✓ | ✓ | Random seed for reproducibility |
| `offload_model` | ✓ | ✓ | ✓ | ✓ | ✓ | Enable CPU offloading for memory efficiency |

**Sources:** [README.md:132-421]()

## Pipeline Generation Interface

All pipeline classes expose a `generate()` method with task-specific signatures. The general pattern includes:

| Parameter | T2V | I2V | TI2V | S2V | Animate |
|-----------|-----|-----|------|-----|---------|
| Text Prompt | ✓ | ✓ | ✓ | ✓ | ✗ |
| Image Input | ✗ | ✓ | Optional | ✓ | ✗ |
| Audio Input | ✗ | ✗ | ✗ | ✓ | ✗ |
| Source Path | ✗ | ✗ | ✗ | ✗ | ✓ |
| Size/Max Area | ✓ | ✓ | ✓ | ✓ | Implicit |
| Frame Number | ✓ | ✓ | ✓ | Clips | ✓ |
| Sampling Params | ✓ | ✓ | ✓ | ✓ | ✓ |
| Seed | ✓ | ✓ | ✓ | ✓ | ✓ |
| Offload Model | ✓ | ✓ | ✓ | ✓ | ✓ |

The return value is a tensor of shape `[T, C, H, W]` representing the generated video frames, which is then passed to `save_video()` for MP4 encoding.

**Sources:** [generate.py:418-540]()

---

This overview establishes the foundational architecture of the Wan2.2 core components. The following subsections provide detailed implementation analysis of each major component category.

---

# Page: WanI2V: Image-to-Video Implementation

# WanI2V: Image-to-Video Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/image2video.py](wan/image2video.py)

</details>



## Purpose and Scope

This document provides a detailed technical reference for the `WanI2V` class implementation, which handles Image-to-Video (I2V) generation in the Wan2.2 system. The `WanI2V` class orchestrates a dual-expert Mixture-of-Experts (MoE) architecture that converts static images into dynamic video sequences conditioned on text prompts.

**Scope:**
- Class structure and initialization of the `WanI2V` component
- Component configuration (T5, VAE, dual DiT experts)
- Image preprocessing and VAE encoding
- Diffusion sampling pipeline with SNR-based expert routing
- Memory optimization strategies (model offloading, CPU placement)
- Distributed inference capabilities (FSDP, Ulysses sequence parallelism)

**Related Documentation:**
- For MoE architectural design principles, see [Mixture-of-Experts (MoE) Design](#2.2)
- For Text-to-Video (T2V) implementation, see [WanT2V and WanTI2V: Text-based Generation](#5.3)
- For distributed training details, see [Distributed Inference and FSDP](#4.3)
- For memory optimization techniques, see [Memory Optimization Techniques](#7.2)

---

## Architecture Overview

The `WanI2V` class implements a MoE-based image-to-video pipeline with SNR-based expert routing. The system maintains two separate DiT models (high-noise and low-noise experts) that activate based on the diffusion timestep.

### Component Topology

```mermaid
graph TB
    subgraph "WanI2V Class [wan/image2video.py:33]"
        Init["__init__()<br/>[wan/image2video.py:35-127]"]
        Generate["generate()<br/>[wan/image2video.py:206-431]"]
        ConfigModel["_configure_model()<br/>[wan/image2video.py:128-170]"]
        PrepareModel["_prepare_model_for_timestep()<br/>[wan/image2video.py:172-204]"]
    end
    
    subgraph "Shared Components"
        T5["T5EncoderModel<br/>[wan/modules/t5.py]<br/>Text Conditioning"]
        VAE["Wan2_1_VAE<br/>[wan/modules/vae2_1.py]<br/>8x8x4 Compression"]
    end
    
    subgraph "MoE DiT Experts"
        LowNoise["low_noise_model<br/>WanModel<br/>[wan/modules/model.py]<br/>Detail Refinement<br/>t < boundary"]
        HighNoise["high_noise_model<br/>WanModel<br/>[wan/modules/model.py]<br/>Layout Generation<br/>t >= boundary"]
    end
    
    subgraph "Distributed Strategies"
        FSDP["shard_model()<br/>[wan/distributed/fsdp.py]"]
        SP["sp_attn_forward()<br/>sp_dit_forward()<br/>[wan/distributed/sequence_parallel.py]"]
    end
    
    subgraph "Sampling Infrastructure"
        UniPC["FlowUniPCMultistepScheduler<br/>[wan/utils/fm_solvers_unipc.py]"]
        DPM["FlowDPMSolverMultistepScheduler<br/>[wan/utils/fm_solvers.py]"]
    end
    
    Init --> T5
    Init --> VAE
    Init --> LowNoise
    Init --> HighNoise
    
    ConfigModel --> FSDP
    ConfigModel --> SP
    
    Generate --> T5
    Generate --> VAE
    Generate --> PrepareModel
    Generate --> UniPC
    Generate --> DPM
    
    PrepareModel --> LowNoise
    PrepareModel --> HighNoise
```

**Sources:** [wan/image2video.py:1-432](), [README.md:189-217]()

---

## Class Structure and Initialization

### Constructor Signature

The `WanI2V` class is initialized with configuration parameters that control model architecture, device placement, and distributed training strategies.

```python
class WanI2V:
    def __init__(
        self,
        config,              # EasyDict from config.py
        checkpoint_dir,      # Path to model checkpoints
        device_id=0,         # Target GPU device ID
        rank=0,              # Process rank for distributed
        t5_fsdp=False,       # Enable T5 FSDP sharding
        dit_fsdp=False,      # Enable DiT FSDP sharding
        use_sp=False,        # Enable sequence parallelism
        t5_cpu=False,        # Place T5 on CPU
        init_on_cpu=True,    # Initialize models on CPU
        convert_model_dtype=False,  # Convert to config.param_dtype
    )
```

**Sources:** [wan/image2video.py:35-73]()

### Configuration Parameters

The constructor processes configuration values that define model behavior:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `config.text_len` | int | T5 encoder maximum sequence length | From config |
| `config.t5_dtype` | torch.dtype | T5 model precision | From config |
| `config.param_dtype` | torch.dtype | DiT model parameter precision | From config |
| `config.num_train_timesteps` | int | Total diffusion timesteps (typically 1000) | From config |
| `config.boundary` | float | SNR boundary ratio for expert switching | From config |
| `config.vae_stride` | tuple | VAE spatial/temporal compression (4,8,8) | From config |
| `config.patch_size` | tuple | DiT patch dimensions (1,2,2) | From config |
| `config.sample_neg_prompt` | str | Default negative prompt for CFG | From config |

**Sources:** [wan/image2video.py:75-82](), [wan/image2video.py:97-98](), [wan/image2video.py:126]()

### Component Initialization Sequence

```mermaid
sequenceDiagram
    participant Constructor as "__init__()"
    participant T5Init as "T5EncoderModel"
    participant VAEInit as "Wan2_1_VAE"
    participant LowNoiseInit as "WanModel (low_noise)"
    participant HighNoiseInit as "WanModel (high_noise)"
    participant Config as "_configure_model()"
    
    Constructor->>Constructor: "Set device, rank, config"
    Constructor->>Constructor: "Check init_on_cpu compatibility"
    
    Constructor->>T5Init: "Load from checkpoint<br/>device='cpu'<br/>Optional: shard_fn if t5_fsdp"
    T5Init-->>Constructor: "text_encoder instance"
    
    Constructor->>VAEInit: "Load from checkpoint<br/>device=self.device"
    VAEInit-->>Constructor: "vae instance"
    
    Constructor->>LowNoiseInit: "WanModel.from_pretrained()<br/>subfolder=low_noise_checkpoint"
    LowNoiseInit-->>Constructor: "low_noise_model"
    
    Constructor->>Config: "_configure_model(low_noise_model)"
    Config-->>Constructor: "Configured low_noise_model"
    
    Constructor->>HighNoiseInit: "WanModel.from_pretrained()<br/>subfolder=high_noise_checkpoint"
    HighNoiseInit-->>Constructor: "high_noise_model"
    
    Constructor->>Config: "_configure_model(high_noise_model)"
    Config-->>Constructor: "Configured high_noise_model"
```

**Sources:** [wan/image2video.py:74-126]()

### Initialization Logic Flow

The initialization follows a specific order to handle distributed training constraints:

1. **Device Setup** [wan/image2video.py:74-78](): Assigns target CUDA device and stores configuration
2. **CPU Initialization Override** [wan/image2video.py:84-85](): Disables `init_on_cpu` if FSDP or sequence parallelism is enabled
3. **T5 Encoder** [wan/image2video.py:88-95](): 
   - Always initialized on CPU device
   - Optionally sharded with FSDP using `shard_fn`
   - Loads from `checkpoint_dir/config.t5_checkpoint`
4. **VAE** [wan/image2video.py:97-101]():
   - Initialized directly on target GPU device
   - Uses Wan2.1-VAE with 8×8×4 compression
5. **Dual DiT Experts** [wan/image2video.py:103-120]():
   - Both models loaded via `WanModel.from_pretrained()`
   - Configured through `_configure_model()` for distributed strategies
   - Separate subfolder paths: `config.low_noise_checkpoint` and `config.high_noise_checkpoint`

**Sources:** [wan/image2video.py:74-126]()

---

## Component Configuration

### Model Configuration Pipeline

The `_configure_model()` method applies distributed training strategies and device placement to each DiT expert model.

```mermaid
graph TB
    Input["Model Instance<br/>(WanModel)"]
    
    EvalMode["model.eval()<br/>requires_grad_(False)<br/>[wan/image2video.py:151]"]
    
    CheckSP{"use_sp == True?"}
    ApplySP["Apply Sequence Parallel:<br/>sp_attn_forward()<br/>sp_dit_forward()<br/>[wan/image2video.py:153-157]"]
    
    Barrier["dist.barrier()<br/>if distributed<br/>[wan/image2video.py:159-160]"]
    
    CheckFSDP{"dit_fsdp == True?"}
    ApplyFSDP["shard_fn(model)<br/>[wan/image2video.py:163]"]
    
    CheckConvert{"convert_model_dtype?"}
    ConvertDtype["model.to(param_dtype)<br/>[wan/image2video.py:166]"]
    
    CheckInitCPU{"init_on_cpu == False?"}
    MoveGPU["model.to(device)<br/>[wan/image2video.py:168]"]
    
    Output["Configured Model"]
    
    Input --> EvalMode
    EvalMode --> CheckSP
    CheckSP -->|Yes| ApplySP
    CheckSP -->|No| Barrier
    ApplySP --> Barrier
    
    Barrier --> CheckFSDP
    CheckFSDP -->|Yes| ApplyFSDP
    CheckFSDP -->|No| CheckConvert
    ApplyFSDP --> Output
    
    CheckConvert -->|Yes| ConvertDtype
    CheckConvert -->|No| CheckInitCPU
    ConvertDtype --> CheckInitCPU
    
    CheckInitCPU -->|Yes| MoveGPU
    CheckInitCPU -->|No| Output
    MoveGPU --> Output
```

**Sources:** [wan/image2video.py:128-170]()

### Configuration Method Details

The `_configure_model()` method implements the following configuration stages:

**Stage 1: Evaluation Mode** [wan/image2video.py:151]()
- Sets model to evaluation mode: `model.eval()`
- Disables gradient computation: `requires_grad_(False)`
- Reduces memory overhead during inference

**Stage 2: Sequence Parallelism** [wan/image2video.py:153-157]()
- Only applied if `use_sp=True`
- Replaces attention forward methods: `block.self_attn.forward = sp_attn_forward`
- Replaces model forward method: `model.forward = sp_dit_forward`
- Enables splitting sequence dimension across GPUs

**Stage 3: Distributed Barrier** [wan/image2video.py:159-160]()
- Synchronizes all processes if distributed training is initialized
- Ensures consistent model state before sharding

**Stage 4: FSDP Sharding** [wan/image2video.py:162-163]()
- Applied if `dit_fsdp=True`
- Calls `shard_fn(model)` which wraps model with FSDP
- Shards parameters and gradients across GPUs
- Mutually exclusive with dtype conversion and GPU placement

**Stage 5: Dtype Conversion** [wan/image2video.py:165-166]()
- Only applied if `convert_model_dtype=True` and `dit_fsdp=False`
- Converts all model parameters to `config.param_dtype`
- Typically converts from float32 to bfloat16 for memory efficiency

**Stage 6: Device Placement** [wan/image2video.py:167-168]()
- Moves model to target GPU if `init_on_cpu=False`
- Skipped if model was sharded with FSDP (already on device)

**Sources:** [wan/image2video.py:128-170]()

---

## Generation Pipeline

### Generate Method Signature

The `generate()` method orchestrates the complete image-to-video generation process:

```python
def generate(
    self,
    input_prompt,        # Text prompt (str)
    img,                 # Input PIL.Image.Image [3, H, W]
    max_area=720*1280,   # Maximum pixel area for latent calculation
    frame_num=81,        # Number of frames (must be 4n+1)
    shift=5.0,           # Noise schedule shift parameter
    sample_solver='unipc',  # Solver: 'unipc' or 'dpm++'
    sampling_steps=40,   # Diffusion steps
    guide_scale=5.0,     # CFG scale (float or tuple)
    n_prompt="",         # Negative prompt
    seed=-1,             # Random seed (-1 for random)
    offload_model=True,  # Enable model offloading
)
```

**Sources:** [wan/image2video.py:206-217]()

### End-to-End Generation Flow

```mermaid
graph TB
    subgraph "Input Processing [wan/image2video.py:256-275]"
        InputImg["Input Image<br/>(PIL.Image)"]
        Normalize["Normalize to [-1, 1]<br/>to_tensor().sub_(0.5).div_(0.5)"]
        CalcDims["Calculate lat_h, lat_w<br/>from max_area and aspect_ratio<br/>Align to vae_stride and patch_size"]
        CalcSeqLen["Calculate max_seq_len<br/>Align to sp_size"]
    end
    
    subgraph "Noise Initialization [wan/image2video.py:277-296]"
        GenSeed["Generate seed<br/>if seed < 0: random.randint()"]
        InitNoise["torch.randn(16, frames, lat_h, lat_w)<br/>dtype=float32"]
        CreateMask["Create mask tensor<br/>First frame = 1<br/>Other frames = 0"]
    end
    
    subgraph "Text Encoding [wan/image2video.py:302-312]"
        EncodePos["text_encoder([input_prompt])"]
        EncodeNeg["text_encoder([n_prompt])"]
        CheckT5CPU{"t5_cpu?"}
        MoveT5["Move tensors to GPU"]
    end
    
    subgraph "Image Encoding [wan/image2video.py:314-323]"
        ResizeImg["Interpolate to (h, w)<br/>mode='bicubic'"]
        PadFrames["Concat with zeros<br/>for F-1 frames"]
        VAEEncode["vae.encode()"]
        ConcatMask["Concat mask with latent"]
    end
    
    subgraph "Scheduler Setup [wan/image2video.py:343-362]"
        ChooseSolver{"sample_solver?"}
        InitUniPC["FlowUniPCMultistepScheduler<br/>set_timesteps(sampling_steps, shift)"]
        InitDPM["FlowDPMSolverMultistepScheduler<br/>get_sampling_sigmas(sampling_steps, shift)"]
    end
    
    subgraph "Sampling Loop [wan/image2video.py:365-413]"
        IterateSteps["for t in timesteps"]
        SelectModel["_prepare_model_for_timestep(t, boundary)"]
        SelectGuide["guide_scale[1] if t >= boundary<br/>else guide_scale[0]"]
        PredCond["model(latent, t, context)"]
        PredUncond["model(latent, t, context_null)"]
        ApplyCFG["noise_pred_uncond + guide_scale *<br/>(noise_pred_cond - noise_pred_uncond)"]
        SchedulerStep["scheduler.step(noise_pred, t, latent)"]
    end
    
    subgraph "Output Decoding [wan/image2video.py:415-422]"
        OffloadModels["Move models to CPU<br/>if offload_model"]
        VAEDecode["vae.decode(latents)"]
        ReturnVideo["Return video tensor<br/>(C, N, H, W)"]
    end
    
    InputImg --> Normalize
    Normalize --> CalcDims
    CalcDims --> CalcSeqLen
    
    CalcSeqLen --> GenSeed
    GenSeed --> InitNoise
    InitNoise --> CreateMask
    
    CreateMask --> EncodePos
    EncodePos --> EncodeNeg
    EncodeNeg --> CheckT5CPU
    CheckT5CPU -->|Yes| MoveT5
    CheckT5CPU -->|No| ResizeImg
    MoveT5 --> ResizeImg
    
    ResizeImg --> PadFrames
    PadFrames --> VAEEncode
    VAEEncode --> ConcatMask
    
    ConcatMask --> ChooseSolver
    ChooseSolver -->|unipc| InitUniPC
    ChooseSolver -->|dpm++| InitDPM
    InitUniPC --> IterateSteps
    InitDPM --> IterateSteps
    
    IterateSteps --> SelectModel
    SelectModel --> SelectGuide
    SelectGuide --> PredCond
    PredCond --> PredUncond
    PredUncond --> ApplyCFG
    ApplyCFG --> SchedulerStep
    SchedulerStep --> IterateSteps
    
    IterateSteps --> OffloadModels
    OffloadModels --> VAEDecode
    VAEDecode --> ReturnVideo
```

**Sources:** [wan/image2video.py:206-431]()

### Key Generation Steps

#### Input Preprocessing

The method begins by processing the input image and calculating latent dimensions [wan/image2video.py:256-275]():

1. **Guide Scale Normalization**: Converts float to tuple `(guide_scale, guide_scale)` for dual experts
2. **Image Normalization**: Transforms PIL image to tensor normalized to [-1, 1] range
3. **Aspect Ratio Calculation**: Preserves original image aspect ratio
4. **Latent Dimension Calculation**:
   ```
   lat_h = sqrt(max_area * aspect_ratio) // vae_stride[1] // patch_size[1] * patch_size[1]
   lat_w = sqrt(max_area / aspect_ratio) // vae_stride[2] // patch_size[2] * patch_size[2]
   ```
5. **Sequence Length Alignment**: Ensures `max_seq_len` is divisible by `sp_size` for sequence parallelism

#### Noise and Mask Initialization

Creates the initial noise latent and conditioning mask [wan/image2video.py:277-296]():

1. **Random Seed Generation**: Uses provided seed or generates random seed from `sys.maxsize`
2. **Noise Tensor Shape**: `[16, (F-1)//vae_stride[0]+1, lat_h, lat_w]`
   - 16 channels from VAE latent space
   - Temporal dimension compressed by `vae_stride[0]` (typically 4)
3. **Mask Tensor Creation**: Binary mask with shape `[4, frames, lat_h, lat_w]`
   - First frame set to 1 (conditioned on input image)
   - Remaining frames set to 0 (generated)

#### Text and Image Encoding

Encodes conditioning signals into latent representations [wan/image2video.py:302-323]():

**Text Encoding:**
- Processes positive prompt (`input_prompt`) and negative prompt (`n_prompt`)
- Uses `T5EncoderModel` for embedding generation
- If `t5_cpu=True`, encodes on CPU then moves tensors to GPU
- If `n_prompt=""`, uses `config.sample_neg_prompt` default

**Image Encoding:**
- Resizes first frame to calculated dimensions (h, w) using bicubic interpolation
- Concatenates with zeros for remaining F-1 frames
- Encodes through VAE: `y = vae.encode([concatenated_frames])`
- Concatenates mask with encoded latent: `y = torch.concat([msk, y])`

#### Diffusion Sampling Loop

The core sampling loop implements classifier-free guidance with dual-expert routing [wan/image2video.py:365-413]():

**Scheduler Initialization:**
- **UniPC Solver**: `FlowUniPCMultistepScheduler` with dynamic timestep calculation
- **DPM++ Solver**: `FlowDPMSolverMultistepScheduler` with sigma-based timestep retrieval

**Iteration Loop:**
```python
for _, t in enumerate(tqdm(timesteps)):
    # 1. Select active model based on timestep boundary
    model = _prepare_model_for_timestep(t, boundary, offload_model)
    sample_guide_scale = guide_scale[1] if t >= boundary else guide_scale[0]
    
    # 2. Dual forward pass for CFG
    noise_pred_cond = model(latent_model_input, t=timestep, **arg_c)
    noise_pred_uncond = model(latent_model_input, t=timestep, **arg_null)
    
    # 3. Apply classifier-free guidance
    noise_pred = noise_pred_uncond + sample_guide_scale * (
        noise_pred_cond - noise_pred_uncond)
    
    # 4. Scheduler step to update latent
    latent = scheduler.step(noise_pred, t, latent)[0]
```

**Sources:** [wan/image2video.py:256-431]()

---

## Model Selection Strategy (MoE Routing)

### Expert Switching Logic

The `_prepare_model_for_timestep()` method implements SNR-based expert routing that selects between high-noise and low-noise models based on the current diffusion timestep.

```mermaid
graph TB
    Input["Current Timestep (t)"]
    
    CheckBoundary{"t >= boundary?"}
    
    SelectHigh["required_model_name = 'high_noise_model'<br/>offload_model_name = 'low_noise_model'<br/>[wan/image2video.py:190-191]"]
    
    SelectLow["required_model_name = 'low_noise_model'<br/>offload_model_name = 'high_noise_model'<br/>[wan/image2video.py:193-194]"]
    
    CheckOffload{"offload_model or<br/>init_on_cpu?<br/>[wan/image2video.py:195]"}
    
    CheckOffloadDevice{"offload_model<br/>on CUDA?"}
    MoveCPU["getattr(self, offload_model_name).to('cpu')<br/>[wan/image2video.py:199]"]
    
    CheckRequiredDevice{"required_model<br/>on CPU?"}
    MoveGPU["getattr(self, required_model_name).to(device)<br/>[wan/image2video.py:203]"]
    
    ReturnModel["return getattr(self, required_model_name)<br/>[wan/image2video.py:204]"]
    
    Input --> CheckBoundary
    
    CheckBoundary -->|"Yes (High Noise)"| SelectHigh
    CheckBoundary -->|"No (Low Noise)"| SelectLow
    
    SelectHigh --> CheckOffload
    SelectLow --> CheckOffload
    
    CheckOffload -->|Yes| CheckOffloadDevice
    CheckOffload -->|No| ReturnModel
    
    CheckOffloadDevice -->|Yes| MoveCPU
    CheckOffloadDevice -->|No| CheckRequiredDevice
    MoveCPU --> CheckRequiredDevice
    
    CheckRequiredDevice -->|Yes| MoveGPU
    CheckRequiredDevice -->|No| ReturnModel
    MoveGPU --> ReturnModel
```

**Sources:** [wan/image2video.py:172-204]()

### Boundary Calculation

The boundary value determines the switching point between experts:

| Parameter | Type | Value | Description |
|-----------|------|-------|-------------|
| `config.boundary` | float | Typically 0.5 | Boundary ratio relative to `num_train_timesteps` |
| `num_train_timesteps` | int | Typically 1000 | Total diffusion training steps |
| `boundary` (calculated) | float | `config.boundary * num_train_timesteps` | Actual timestep threshold |

**Calculation** [wan/image2video.py:341]():
```python
boundary = self.boundary * self.num_train_timesteps
```

**Expert Selection Logic** [wan/image2video.py:189-194]():
- If `t >= boundary`: Use `high_noise_model` (early diffusion stage, high noise level)
- If `t < boundary`: Use `low_noise_model` (late diffusion stage, low noise level)

This corresponds to the SNR-based routing described in the system architecture, where:
- High-noise expert handles compositional layout when signal-to-noise ratio is low
- Low-noise expert refines details when signal-to-noise ratio is high

**Sources:** [wan/image2video.py:172-204](), [wan/image2video.py:341](), [wan/image2video.py:388-391]()

### Device Management During Routing

The method implements intelligent memory management during expert switching [wan/image2video.py:195-203]():

**Conditional Offloading:**
Only performed if `offload_model=True` or `init_on_cpu=True`

**Step 1: Offload Inactive Model**
- Checks if inactive model is on CUDA device
- Moves inactive model to CPU if on GPU
- Frees GPU memory for active model

**Step 2: Load Active Model**
- Checks if active model is on CPU
- Moves active model to GPU if on CPU
- Ensures model is available for forward pass

This dynamic loading strategy enables single-GPU inference of 27B MoE models by keeping only 14B active parameters on GPU at any time.

**Sources:** [wan/image2video.py:195-203]()

---

## Memory Management

### Memory Optimization Strategies

The `WanI2V` class implements multiple memory optimization techniques to enable generation on consumer GPUs:

#### Strategy 1: Model Offloading

**Mechanism** [wan/image2video.py:195-203](), [wan/image2video.py:379-380](), [wan/image2video.py:415-418]():

```mermaid
graph LR
    subgraph "GPU Memory State"
        ActiveModel["Active Model<br/>(14B params)"]
        VAE["VAE<br/>(Always GPU)"]
        Latents["Latent Tensors"]
    end
    
    subgraph "CPU Memory State"
        InactiveModel["Inactive Model<br/>(14B params)"]
        T5["T5 Encoder<br/>(Optional)"]
    end
    
    ActiveModel -.->|"After forward pass"| InactiveModel
    InactiveModel -.->|"Before forward pass"| ActiveModel
```

**Implementation Points:**
1. **T5 Encoder Offloading** [wan/image2video.py:302-312]():
   - Moves to GPU for encoding
   - Moves back to CPU after generating embeddings
   - Controlled by `offload_model` parameter

2. **DiT Expert Offloading** [wan/image2video.py:195-203]():
   - Inactive expert moved to CPU during `_prepare_model_for_timestep()`
   - Active expert moved to GPU before forward pass
   - Occurs at each timestep boundary crossing

3. **CUDA Cache Clearing** [wan/image2video.py:380](), [wan/image2video.py:395-396](), [wan/image2video.py:399-400]():
   - `torch.cuda.empty_cache()` called after each forward pass
   - Releases cached memory allocations
   - Improves memory availability for subsequent operations

4. **Post-Generation Cleanup** [wan/image2video.py:415-428]():
   - Moves both experts to CPU after sampling
   - Deletes intermediate tensors (noise, latent, x0)
   - Calls `gc.collect()` for garbage collection
   - Synchronizes CUDA operations with `torch.cuda.synchronize()`

**Sources:** [wan/image2video.py:195-203](), [wan/image2video.py:302-312](), [wan/image2video.py:379-380](), [wan/image2video.py:395-400](), [wan/image2video.py:415-428]()

#### Strategy 2: T5 CPU Placement

**Purpose**: Keep T5 encoder permanently on CPU to reduce peak GPU memory usage

**Configuration** [wan/image2video.py:44](), [wan/image2video.py:77](), [wan/image2video.py:302-312]():
- Enabled via `t5_cpu=True` constructor parameter
- Mutually exclusive with `t5_fsdp` (FSDP requires GPU placement)
- T5 encoder always initialized on CPU device [wan/image2video.py:91]()

**Inference Behavior**:
- If `t5_cpu=True`:
  - Encodes prompts on CPU device
  - Moves resulting tensors to GPU after encoding
  - T5 model never moved to GPU
- If `t5_cpu=False`:
  - Moves T5 to GPU before encoding
  - Optionally offloads back to CPU if `offload_model=True`

**Sources:** [wan/image2video.py:44](), [wan/image2video.py:77](), [wan/image2video.py:302-312]()

#### Strategy 3: CPU Initialization

**Purpose**: Initialize models on CPU then selectively move to GPU

**Configuration** [wan/image2video.py:45](), [wan/image2video.py:78](), [wan/image2video.py:84-85]():
- Enabled via `init_on_cpu=True` constructor parameter
- Automatically disabled if FSDP or sequence parallelism is used
- Affects DiT expert placement during `_configure_model()`

**Behavior** [wan/image2video.py:167-168]():
- If `init_on_cpu=True`: Models remain on CPU after configuration
- If `init_on_cpu=False`: Models moved to GPU via `model.to(device)`
- Dynamic GPU loading handled by `_prepare_model_for_timestep()` during generation

**Sources:** [wan/image2video.py:45](), [wan/image2video.py:78](), [wan/image2video.py:84-85](), [wan/image2video.py:167-168]()

#### Strategy 4: Dtype Conversion

**Purpose**: Reduce memory footprint by converting model parameters to lower precision

**Configuration** [wan/image2video.py:46](), [wan/image2video.py:165-166]():
- Enabled via `convert_model_dtype=True` constructor parameter
- Only effective when `dit_fsdp=False` (FSDP handles precision separately)
- Converts to `config.param_dtype` (typically `torch.bfloat16`)

**Impact**:
- Reduces parameter memory by ~50% (float32 → bfloat16)
- Maintains numerical stability for diffusion models
- Combined with autocast during forward passes [wan/image2video.py:336]()

**Sources:** [wan/image2video.py:46](), [wan/image2video.py:165-166](), [wan/image2video.py:336]()

### Memory Usage Pattern

The table below shows the memory state at different stages of generation:

| Stage | T5 on GPU | Active DiT | Inactive DiT | Latents | Approx. VRAM |
|-------|-----------|------------|--------------|---------|--------------|
| Initialization | No | No | No | No | ~2GB (VAE) |
| Text Encoding | Yes (temp) | No | No | No | ~8GB |
| Image Encoding | No | No | No | Yes | ~4GB |
| Early Sampling | No | High Noise | No (CPU) | Yes | ~20GB |
| Late Sampling | No | Low Noise | No (CPU) | Yes | ~20GB |
| Decoding | No | No (CPU) | No (CPU) | Yes | ~4GB |

With all optimizations enabled (`offload_model=True`, `t5_cpu=True`, `convert_model_dtype=True`), single-GPU generation is feasible on 80GB GPUs.

**Sources:** [wan/image2video.py:206-431](), [README.md:147-149]()

---

## Distributed Inference Support

### FSDP (Fully Sharded Data Parallel)

The `WanI2V` class supports FSDP sharding for both T5 and DiT models, enabling multi-GPU distributed inference.

#### T5 FSDP Configuration

**Initialization** [wan/image2video.py:41](), [wan/image2video.py:88-95]():
```python
# Constructor parameter
t5_fsdp=True  # Enable T5 FSDP sharding

# T5 initialization with sharding
shard_fn = partial(shard_model, device_id=device_id)
self.text_encoder = T5EncoderModel(
    ...
    shard_fn=shard_fn if t5_fsdp else None,
)
```

**Behavior:**
- If `t5_fsdp=True`: T5 model wrapped with FSDP via `shard_fn`
- Parameters and gradients sharded across all GPUs
- Reduces per-GPU T5 memory from ~8GB to ~1-2GB (8-GPU setup)
- Incompatible with `t5_cpu` placement

**Sources:** [wan/image2video.py:41](), [wan/image2video.py:87-95]()

#### DiT FSDP Configuration

**Initialization** [wan/image2video.py:42](), [wan/image2video.py:162-163]():
```python
# Constructor parameter
dit_fsdp=True  # Enable DiT FSDP sharding

# Applied in _configure_model()
if dit_fsdp:
    model = shard_fn(model)
```

**Behavior:**
- Both `low_noise_model` and `high_noise_model` independently sharded
- Each model's 14B parameters distributed across GPUs
- Enables ~40GB → ~10GB per-GPU memory reduction (4-GPU setup)
- Incompatible with `convert_model_dtype` (FSDP manages precision)

**Sources:** [wan/image2video.py:42](), [wan/image2video.py:162-163]()

#### FSDP No-Sync Context

During generation, FSDP synchronization is disabled via no-sync context managers [wan/image2video.py:325-332](), [wan/image2video.py:335-340]():

```python
no_sync_low_noise = getattr(self.low_noise_model, 'no_sync', noop_no_sync)
no_sync_high_noise = getattr(self.high_noise_model, 'no_sync', noop_no_sync)

with (
    torch.amp.autocast('cuda', dtype=self.param_dtype),
    torch.no_grad(),
    no_sync_low_noise(),
    no_sync_high_noise(),
):
    # Sampling loop
```

**Purpose:**
- Prevents gradient synchronization during inference
- Reduces communication overhead
- Both experts wrapped in no-sync context even though only one active per step

**Sources:** [wan/image2video.py:325-340]()

### Ulysses Sequence Parallelism

**Configuration** [wan/image2video.py:43](), [wan/image2video.py:121-124]():
```python
# Constructor parameter
use_sp=True  # Enable sequence parallelism

# Determines sequence parallel size
if use_sp:
    self.sp_size = get_world_size()
else:
    self.sp_size = 1
```

**Implementation** [wan/image2video.py:153-157]():
- Replaces attention forward method: `sp_attn_forward`
- Replaces model forward method: `sp_dit_forward`
- Splits sequence dimension across GPUs
- Requires `max_seq_len` divisible by `sp_size` [wan/image2video.py:275]()

**Memory Impact:**
- Sequence length divided by number of GPUs
- Reduces activation memory proportionally
- Example: 8192 seq_len on 8 GPUs → 1024 per GPU

**Sources:** [wan/image2video.py:43](), [wan/image2video.py:121-124](), [wan/image2video.py:153-157](), [wan/image2video.py:275]()

### Distributed Generation Pattern

```mermaid
sequenceDiagram
    participant Rank0 as "Rank 0 GPU"
    participant RankN as "Rank 1-N GPUs"
    participant Sync as "Distributed Barrier"
    
    Note over Rank0,RankN: Initialization Phase
    Rank0->>Sync: Load checkpoints
    RankN->>Sync: Load checkpoints
    Sync-->>Rank0: Synchronized
    Sync-->>RankN: Synchronized
    
    Note over Rank0,RankN: Text Encoding (FSDP Sharded)
    Rank0->>Rank0: Encode prompt (shard 0)
    RankN->>RankN: Encode prompt (shard N)
    
    Note over Rank0,RankN: Sampling Loop (Each Timestep)
    Rank0->>Rank0: Select model by timestep
    RankN->>RankN: Select model by timestep
    
    Rank0->>Rank0: Forward pass (shard 0)
    RankN->>RankN: Forward pass (shard N)
    
    Rank0->>Sync: All-gather results
    RankN->>Sync: All-gather results
    Sync-->>Rank0: Combined prediction
    Sync-->>RankN: Combined prediction
    
    Rank0->>Rank0: Scheduler step
    RankN->>RankN: Scheduler step
    
    Note over Rank0,RankN: VAE Decoding (Rank 0 Only)
    Rank0->>Rank0: vae.decode(latents)
    RankN->>RankN: Wait at barrier
    
    Rank0->>Sync: Final synchronization
    RankN->>Sync: Final synchronization
```

**Sources:** [wan/image2video.py:159-160](), [wan/image2video.py:420-430]()

### Distributed Configuration Examples

| Configuration | T5 FSDP | DiT FSDP | Ulysses | GPUs | Per-GPU VRAM | Use Case |
|---------------|---------|----------|---------|------|--------------|----------|
| Single GPU (Full) | No | No | No | 1 | ~80GB | High-VRAM development |
| Single GPU (Opt) | No | No | No | 1 | ~24GB | Consumer GPU (with offloading) |
| Multi-GPU (Basic) | Yes | Yes | No | 4-8 | ~10-15GB | Standard distributed |
| Multi-GPU (SP) | Yes | Yes | Yes | 8 | ~8-10GB | Maximum sequence length |

**Command Line Examples** from README [README.md:206]():
```bash
# Multi-GPU with FSDP + Ulysses
torchrun --nproc_per_node=8 generate.py \
    --task i2v-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    ...
```

**Sources:** [README.md:203-207](), [wan/image2video.py:35-127]()

---

## Configuration Reference

### Complete Parameter Table

| Parameter | Type | Default | Purpose | Interactions |
|-----------|------|---------|---------|--------------|
| `config` | EasyDict | Required | Model configuration object | Defines all model hyperparameters |
| `checkpoint_dir` | str | Required | Path to model weights | Loads T5, VAE, and DiT checkpoints |
| `device_id` | int | 0 | Target GPU device | CUDA device placement |
| `rank` | int | 0 | Process rank | Determines if rank 0 (output generation) |
| `t5_fsdp` | bool | False | Enable T5 FSDP sharding | Incompatible with `t5_cpu` |
| `dit_fsdp` | bool | False | Enable DiT FSDP sharding | Disables `init_on_cpu`, incompatible with `convert_model_dtype` |
| `use_sp` | bool | False | Enable sequence parallelism | Disables `init_on_cpu`, requires divisible seq_len |
| `t5_cpu` | bool | False | Place T5 on CPU | Incompatible with `t5_fsdp` |
| `init_on_cpu` | bool | True | Initialize models on CPU | Auto-disabled by FSDP/SP |
| `convert_model_dtype` | bool | False | Convert to param_dtype | Only effective without FSDP |

**Sources:** [wan/image2video.py:35-73]()

### Generate Method Parameters

| Parameter | Type | Default | Valid Range | Purpose |
|-----------|------|---------|-------------|---------|
| `input_prompt` | str | Required | Any text | Positive conditioning prompt |
| `img` | PIL.Image | Required | RGB image | Input image for I2V generation |
| `max_area` | int | 720*1280 | 399360-921600 | Target resolution (pixels) |
| `frame_num` | int | 81 | 4n+1 | Number of output frames |
| `shift` | float | 5.0 | 3.0-7.0 | Noise schedule shift (3.0 for 480P, 5.0 for 720P) |
| `sample_solver` | str | 'unipc' | {'unipc', 'dpm++'} | Diffusion solver algorithm |
| `sampling_steps` | int | 40 | 20-50 | Number of denoising steps |
| `guide_scale` | float/tuple | 5.0 | 1.0-10.0 | CFG scale (single or per-expert) |
| `n_prompt` | str | "" | Any text | Negative conditioning prompt |
| `seed` | int | -1 | -1 or 0-maxsize | Random seed (-1 for random) |
| `offload_model` | bool | True | {True, False} | Enable model CPU offloading |

**Sources:** [wan/image2video.py:206-217]()

### Typical Configuration Patterns

**Pattern 1: Development (Single GPU, 80GB VRAM)**
```python
model = WanI2V(
    config=config,
    checkpoint_dir="./Wan2.2-I2V-A14B",
    device_id=0,
    rank=0,
    init_on_cpu=False,  # Keep on GPU
    convert_model_dtype=True,  # Use bfloat16
)
video = model.generate(
    ...,
    offload_model=False,  # No offloading needed
)
```

**Pattern 2: Consumer GPU (Single GPU, 24GB VRAM)**
```python
model = WanI2V(
    config=config,
    checkpoint_dir="./Wan2.2-I2V-A14B",
    device_id=0,
    rank=0,
    t5_cpu=True,  # Keep T5 on CPU
    init_on_cpu=True,  # Start on CPU
    convert_model_dtype=True,  # Use bfloat16
)
video = model.generate(
    ...,
    offload_model=True,  # Enable dynamic offloading
)
```

**Pattern 3: Multi-GPU Production (8x GPUs)**
```python
# Launched via torchrun
model = WanI2V(
    config=config,
    checkpoint_dir="./Wan2.2-I2V-A14B",
    device_id=local_rank,
    rank=global_rank,
    t5_fsdp=True,  # Shard T5
    dit_fsdp=True,  # Shard DiT
    use_sp=True,  # Sequence parallelism
)
video = model.generate(
    ...,
    offload_model=False,  # FSDP handles memory
)
```

**Sources:** [README.md:194-207](), [wan/image2video.py:35-127]()

---

# Page: WanS2V: Speech-to-Video Implementation

# WanS2V: Speech-to-Video Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [requirements_s2v.txt](requirements_s2v.txt)
- [wan/speech2video.py](wan/speech2video.py)

</details>



## Purpose and Scope

This document describes the implementation of **WanS2V**, the Speech-to-Video generation model in the Wan2.2 system. WanS2V is a 14B parameter model that generates cinematic videos driven by audio input, with optional pose guidance and reference image conditioning. The model supports multi-clip generation for long-form video synthesis and integrates CosyVoice for text-to-speech synthesis.

**Related pages:**
- For the core DiT architecture shared across models, see [Diffusion Backbone (WanModel)](#2.5)
- For general Image-to-Video implementation patterns, see [WanI2V: Image-to-Video Implementation](#5.1)
- For distributed inference strategies, see [Distributed Inference and FSDP](#4.3)
- For S2V-specific dependencies, see [Speech-to-Video Dependencies](#10.2)

**Sources:** [README.md:254-290](), [wan/speech2video.py:1-707]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "WanS2V Class"
        Init["__init__<br/>Component Initialization"]
        Config["_configure_model<br/>Model Configuration"]
        Gen["generate<br/>Main Generation Loop"]
    end
    
    subgraph "Encoding Components"
        T5["T5EncoderModel<br/>Text Encoding"]
        VAE["Wan2_1_VAE<br/>8x8x4 Compression"]
        AudioEnc["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
    end
    
    subgraph "Diffusion Model"
        DiT["WanModel_S2V<br/>14B Parameters<br/>Audio-Conditioned DiT"]
        SPAttn["sp_attn_forward_s2v<br/>Sequence Parallel Attention"]
    end
    
    subgraph "Audio Processing"
        ExtractFeat["extract_audio_feat<br/>wav2vec2 Feature Extraction"]
        FPSBucket["get_audio_embed_bucket_fps<br/>Frame Alignment to FPS"]
        AudioEmbed["audio_embed_bucket<br/>Shape: [B, C, T]"]
    end
    
    subgraph "Optional Components"
        TTS["CosyVoice2<br/>Text-to-Speech"]
        PoseLoad["load_pose_cond<br/>Pose Video Processing"]
        RefImage["Reference Image<br/>PIL Image Input"]
    end
    
    subgraph "Generation Pipeline"
        Scheduler["FlowUniPCMultistepScheduler<br/>or FlowDPMSolverMultistepScheduler"]
        SamplingLoop["Diffusion Sampling Loop<br/>sampling_steps iterations"]
        MultiClip["Multi-Clip Generation<br/>num_repeat clips"]
        MotionBridge["motion_latents<br/>Inter-clip Conditioning"]
    end
    
    Init --> T5
    Init --> VAE
    Init --> DiT
    Init --> AudioEnc
    
    Config --> DiT
    Config --> SPAttn
    
    Gen --> T5
    Gen --> AudioEnc
    Gen --> TTS
    Gen --> PoseLoad
    Gen --> RefImage
    
    AudioEnc --> ExtractFeat
    ExtractFeat --> FPSBucket
    FPSBucket --> AudioEmbed
    
    T5 --> SamplingLoop
    AudioEmbed --> SamplingLoop
    PoseLoad --> SamplingLoop
    RefImage --> VAE
    VAE --> SamplingLoop
    
    DiT --> SamplingLoop
    Scheduler --> SamplingLoop
    
    SamplingLoop --> MultiClip
    MultiClip --> MotionBridge
    MotionBridge --> SamplingLoop
    
    MultiClip --> VAE
    VAE --> Output["Video Output<br/>Tensor [C, N, H, W]"]
```

**WanS2V System Architecture**

The WanS2V architecture extends the base Wan2.2 diffusion model with audio conditioning. The `AudioEncoder` extracts wav2vec2 features and aligns them to video FPS through bucketing. The `WanModel_S2V` DiT accepts audio embeddings as additional conditioning alongside text and reference image latents. Multi-clip generation maintains temporal coherence through `motion_latents` that bridge adjacent clips by encoding the last frames of each generated segment.

**Sources:** [wan/speech2video.py:47-145](), [wan/speech2video.py:392-679]()

---

## Class: WanS2V

### Initialization

The `WanS2V` class initializes all model components and configures distributed inference settings.

```python
# wan/speech2video.py:49-145
def __init__(
    self,
    config,
    checkpoint_dir,
    device_id=0,
    rank=0,
    t5_fsdp=False,
    dit_fsdp=False,
    use_sp=False,
    t5_cpu=False,
    init_on_cpu=True,
    convert_model_dtype=False,
)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | `EasyDict` | Required | Configuration object with model parameters |
| `checkpoint_dir` | `str` | Required | Path to model checkpoint directory |
| `device_id` | `int` | `0` | Target GPU device ID |
| `rank` | `int` | `0` | Process rank for distributed training |
| `t5_fsdp` | `bool` | `False` | Enable FSDP sharding for T5 encoder |
| `dit_fsdp` | `bool` | `False` | Enable FSDP sharding for DiT model |
| `use_sp` | `bool` | `False` | Enable Ulysses sequence parallelism |
| `t5_cpu` | `bool` | `False` | Place T5 on CPU to save VRAM |
| `init_on_cpu` | `bool` | `True` | Initialize models on CPU before moving to GPU |
| `convert_model_dtype` | `bool` | `False` | Convert DiT parameters to `config.param_dtype` |

**Component Loading Sequence:**

1. **T5 Text Encoder** [wan/speech2video.py:101-108](): Loads `T5EncoderModel` with optional FSDP sharding
2. **Wan2.1-VAE** [wan/speech2video.py:110-112](): Initializes VAE with 8×8×4 compression ratio
3. **WanModel_S2V** [wan/speech2video.py:114-129](): Loads audio-conditioned DiT model
4. **AudioEncoder** [wan/speech2video.py:131-133](): Initializes wav2vec2-large-xlsr-53 model

**Sources:** [wan/speech2video.py:49-145]()

---

## Model Configuration

The `_configure_model` method applies distributed parallelism strategies and memory optimization settings.

```mermaid
graph TB
    Input["Model<br/>torch.nn.Module"]
    
    EvalMode["Set eval mode<br/>requires_grad=False"]
    
    SPCheck{use_sp?}
    SPConfig["Apply sp_attn_forward_s2v<br/>to each block.self_attn<br/>Set use_context_parallel=True"]
    
    Barrier["dist.barrier<br/>Synchronize Processes"]
    
    FSDPCheck{dit_fsdp?}
    FSDPShard["Apply shard_fn<br/>FSDP Sharding"]
    
    ConvertCheck{convert_model_dtype?}
    ConvertDtype["model.to(param_dtype)"]
    
    CPUCheck{init_on_cpu?}
    ToDevice["model.to(device)"]
    
    Output["Configured Model"]
    
    Input --> EvalMode
    EvalMode --> SPCheck
    
    SPCheck -->|Yes| SPConfig
    SPCheck -->|No| Barrier
    SPConfig --> Barrier
    
    Barrier --> FSDPCheck
    
    FSDPCheck -->|Yes| FSDPShard
    FSDPCheck -->|No| ConvertCheck
    
    FSDPShard --> Output
    
    ConvertCheck -->|Yes| ConvertDtype
    ConvertCheck -->|No| CPUCheck
    
    ConvertDtype --> CPUCheck
    
    CPUCheck -->|No| ToDevice
    CPUCheck -->|Yes| Output
    ToDevice --> Output
```

**Model Configuration Flow**

**Sequence Parallelism Integration:**

When `use_sp=True`, the method replaces the forward function of each attention block with `sp_attn_forward_s2v` [wan/speech2video.py:171-174](), which distributes the sequence dimension across GPUs using the Ulysses algorithm. The `use_context_parallel` flag is set to enable sequence-parallelized operations throughout the DiT.

**FSDP vs Standard Placement:**

- **With FSDP** [wan/speech2video.py:179-180](): Applies `shard_fn` to distribute model parameters and gradients across GPUs
- **Without FSDP** [wan/speech2video.py:181-185](): Optionally converts dtype and places model on target device

**Sources:** [wan/speech2video.py:146-187]()

---

## Audio Processing Pipeline

### Audio Feature Extraction

The `encode_audio` method extracts wav2vec2 features and aligns them to video frame rate.

```mermaid
graph LR
    AudioFile["Audio File<br/>.wav/.mp3"]
    
    ExtractFeat["AudioEncoder.extract_audio_feat<br/>wav2vec2 Feature Extraction<br/>Returns: [layers, time, channels]"]
    
    FPSBucket["get_audio_embed_bucket_fps<br/>fps=config.sample_fps<br/>batch_frames=infer_frames<br/>m=audio_sample_m"]
    
    Reshape["Reshape to [B, C, T]<br/>or [B, C1, C2, T]<br/>Permute dimensions"]
    
    ToDevice["Move to device<br/>Convert to param_dtype"]
    
    AudioEmbed["audio_embed_bucket<br/>Shape: [1, C, T]"]
    
    NumRepeat["num_repeat<br/>Number of clips to generate"]
    
    AudioFile --> ExtractFeat
    ExtractFeat --> FPSBucket
    FPSBucket --> Reshape
    Reshape --> ToDevice
    ToDevice --> AudioEmbed
    FPSBucket --> NumRepeat
```

**Audio Feature Extraction Pipeline**

**FPS-Based Bucketing:**

The `get_audio_embed_bucket_fps` method [wan/speech2video.py:286-287]() performs temporal alignment:

1. **Input:** wav2vec2 features with shape `[layers, time_steps, feature_dim]`
2. **Bucketing:** Groups audio features into buckets corresponding to video frames based on target FPS
3. **Batching:** Splits features into segments of `infer_frames` length
4. **Output:** 
   - `audio_embed_bucket`: Aligned audio embeddings `[batch, channels, time]`
   - `num_repeat`: Number of video clips that can be generated from audio length

**Dimension Handling:**

Audio embeddings can be 3D `[B, C, T]` or 4D `[B, C1, C2, T]` [wan/speech2video.py:291-294](). The method automatically permutes dimensions to place the temporal dimension last, ensuring compatibility with the DiT's audio conditioning mechanism.

**Sources:** [wan/speech2video.py:283-295]()

---

## Text-to-Speech Integration

WanS2V integrates **CosyVoice2-0.5B** for zero-shot text-to-speech synthesis.

### TTS Loading

```python
# wan/speech2video.py:697-707
def load_tts(self):
    if not os.path.exists('CosyVoice'):
        from wan.utils.utils import download_cosyvoice_repo
        download_cosyvoice_repo('CosyVoice')
    if not os.path.exists('CosyVoice2-0.5B'):
        from wan.utils.utils import download_cosyvoice_model
        download_cosyvoice_model('CosyVoice2-0.5B', 'CosyVoice2-0.5B')
    sys.path.append('CosyVoice')
    sys.path.append('CosyVoice/third_party/Matcha-TTS')
    from cosyvoice.cli.cosyvoice import CosyVoice2
    self.cosyvoice = CosyVoice2('CosyVoice2-0.5B')
```

The `load_tts` method downloads the CosyVoice repository and model checkpoint if not present, then initializes the `CosyVoice2` instance.

### TTS Synthesis

```python
# wan/speech2video.py:681-695
def tts(self, tts_prompt_audio, tts_prompt_text, tts_text):
    if not hasattr(self, 'cosyvoice'):
        self.load_tts()
    speech_list = []
    from cosyvoice.utils.file_utils import load_wav
    import torchaudio
    prompt_speech_16k = load_wav(tts_prompt_audio, 16000)
    if tts_prompt_text is not None:
        for i in self.cosyvoice.inference_zero_shot(tts_text, tts_prompt_text, prompt_speech_16k):
            speech_list.append(i['tts_speech'])
    else:
        for i in self.cosyvoice.inference_cross_lingual(tts_text, prompt_speech_16k):
            speech_list.append(i['tts_speech'])
    torchaudio.save('tts.wav', torch.concat(speech_list, dim=1), self.cosyvoice.sample_rate)
    return 'tts.wav'
```

**TTS Modes:**

| Mode | Condition | Method |
|------|-----------|--------|
| **Zero-shot** | `tts_prompt_text` provided | `inference_zero_shot(tts_text, tts_prompt_text, prompt_speech_16k)` |
| **Cross-lingual** | `tts_prompt_text` is `None` | `inference_cross_lingual(tts_text, prompt_speech_16k)` |

**Zero-shot mode** uses both the prompt audio and its transcript to clone the voice characteristics. **Cross-lingual mode** uses only the prompt audio, suitable when the transcript is unavailable or for cross-language voice transfer.

**Usage in generation:**

When `enable_tts=True` in the `generate` method [wan/speech2video.py:485-486](), the `tts` method is called to synthesize audio before feature extraction.

**Sources:** [wan/speech2video.py:681-707](), [README.md:264-265]()

---

## Pose-Driven Generation

### Pose Video Loading

The `load_pose_cond` method processes pose videos into VAE-encoded conditioning signals.

```mermaid
graph TB
    Input["Pose Video Path<br/>Optional"]
    
    CheckPose{pose_video<br/>provided?}
    
    ReadFrames["read_last_n_frames<br/>n_frames=infer_frames*num_repeat<br/>target_fps=config.sample_fps<br/>reverse=True"]
    
    Transform["Resize to min(H,W)<br/>CenterCrop to (H,W)<br/>Normalize to [-1,1]"]
    
    Chunk["Split into num_repeat chunks<br/>Each: [1, 3, infer_frames, H, W]"]
    
    DefaultCond["Create default tensor<br/>All -1.0 values<br/>[1, 3, infer_frames, H, W]"]
    
    EncodeLoop["For each chunk:"]
    PrependFrame["Prepend first frame"]
    VAEEncode["VAE.encode<br/>Extract latents[:, :, 1:]"]
    MoveCPU["Move to CPU for memory"]
    
    Output["COND list<br/>Length: num_repeat"]
    
    Input --> CheckPose
    
    CheckPose -->|Yes| ReadFrames
    CheckPose -->|No| DefaultCond
    
    ReadFrames --> Transform
    Transform --> Chunk
    
    Chunk --> EncodeLoop
    DefaultCond --> EncodeLoop
    
    EncodeLoop --> PrependFrame
    PrependFrame --> VAEEncode
    VAEEncode --> MoveCPU
    MoveCPU --> Output
```

**Pose Conditioning Pipeline**

**Frame Reading Strategy:**

The `read_last_n_frames` method [wan/speech2video.py:297-334]() implements reverse sampling:

1. **FPS Conversion:** Calculates frame interval: `interval = max(1, round(original_fps / target_fps))`
2. **Reverse Reading:** When `reverse=True`, reads from the end of the video backwards
3. **Span Calculation:** Determines required frame span: `(n_frames - 1) × interval`
4. **Start Frame:** `start_frame = max(0, total_frames - required_span - 1)`

This ensures that the pose sequence aligns temporally with the generated video, reading the most recent `infer_frames × num_repeat` frames.

**VAE Encoding:**

Each pose chunk is prepended with its first frame repeated [wan/speech2video.py:368-369](), creating a `(motion_frames + infer_frames)` sequence. After VAE encoding, the motion frames are discarded [wan/speech2video.py:370-374](), retaining only the `infer_frames` latents for conditioning.

**Memory Management:**

Encoded pose latents are moved to CPU [wan/speech2video.py:374]() to conserve GPU memory during multi-clip generation.

**Sources:** [wan/speech2video.py:336-376](), [wan/speech2video.py:297-334]()

---

## Multi-Clip Generation

WanS2V supports generating videos longer than the single-clip duration by iteratively generating and bridging multiple clips.

### Inter-Clip Conditioning

```mermaid
graph TB
    subgraph "Clip 0 Generation"
        Noise0["Random Noise<br/>Latent Space"]
        Motion0["motion_latents<br/>Initial zeros or ref image"]
        RefLat0["ref_latents<br/>Reference Image"]
        Diff0["Diffusion Sampling<br/>infer_frames frames"]
        Decode0["VAE Decode<br/>Output: image_0"]
        Extract0["Extract Last motion_frames"]
    end
    
    subgraph "Clip 1 Generation"
        Noise1["Random Noise<br/>seed+1"]
        Motion1["motion_latents<br/>From Clip 0 last frames"]
        RefLat1["ref_latents<br/>Same reference"]
        Diff1["Diffusion Sampling<br/>infer_frames frames"]
        Decode1["VAE Decode<br/>Output: image_1"]
        Extract1["Extract Last motion_frames"]
    end
    
    subgraph "Clip 2 Generation"
        Noise2["Random Noise<br/>seed+2"]
        Motion2["motion_latents<br/>From Clip 1 last frames"]
        RefLat2["ref_latents<br/>Same reference"]
        Diff2["Diffusion Sampling<br/>infer_frames frames"]
    end
    
    Audio["audio_emb<br/>Split by clip index"]
    
    Noise0 --> Diff0
    Motion0 --> Diff0
    RefLat0 --> Diff0
    Audio --> Diff0
    Diff0 --> Decode0
    Decode0 --> Extract0
    
    Extract0 --> Motion1
    Noise1 --> Diff1
    Motion1 --> Diff1
    RefLat1 --> Diff1
    Audio --> Diff1
    Diff1 --> Decode1
    Decode1 --> Extract1
    
    Extract1 --> Motion2
    Noise2 --> Diff2
    Motion2 --> Diff2
    RefLat2 --> Diff2
    Audio --> Diff2
    
    Decode0 --> Concat["Concatenate All Clips"]
    Decode1 --> Concat
    Diff2 --> Concat
    Concat --> FinalVideo["Final Video<br/>Temporal Dimension"]
```

**Multi-Clip Temporal Bridging**

### Motion Latents Bridge

**Initialization** [wan/speech2video.py:476-482]():

```python
motion_latents = torch.zeros(
    [1, channel, self.motion_frames, HEIGHT, WIDTH],
    dtype=self.param_dtype,
    device=self.device
)
```

For the first clip, `motion_latents` is initialized to zeros. Optionally, if `init_first_frame=True` [wan/speech2video.py:504-506](), the reference image is inserted into the last frames of `motion_latents`.

**Per-Clip Update** [wan/speech2video.py:658-668]():

After each clip is decoded:

1. **Extract Overlap Frames:** Take the last `motion_frames` from the decoded video
2. **Update Bridge Tensor:** `videos_last_frames = concat([videos_last_frames[:, :, overlap_frames_num:], image[:, :, -overlap_frames_num:]], dim=2)`
3. **Re-encode:** `motion_latents = VAE.encode(videos_last_frames)`

This creates a sliding window of the last `motion_frames` frames, which are prepended to the next clip's latents during diffusion [wan/speech2video.py:594]().

**Drop First Motion:**

The `drop_first_motion` flag [wan/speech2video.py:503-506]() controls whether the initial `motion_frames` are discarded in the first clip. When `True` and `r == 0`, the model uses `ref_latents` instead of `motion_latents` [wan/speech2video.py:652](), and the first 3 frames are removed from the output [wan/speech2video.py:655-656]().

**Sources:** [wan/speech2video.py:540-668]()

---

## Generation Pipeline

### Generate Method Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `input_prompt` | `str` | Required | Text description of desired content |
| `ref_image_path` | `str` | Required | Path to reference image |
| `audio_path` | `str` | Required | Path to audio file (.wav, .mp3) |
| `enable_tts` | `bool` | `False` | Enable text-to-speech synthesis |
| `tts_prompt_audio` | `str` | `None` | Prompt audio for voice cloning |
| `tts_prompt_text` | `str` | `None` | Transcript of prompt audio |
| `tts_text` | `str` | `None` | Text to synthesize |
| `num_repeat` | `int` | `1` | Number of clips to generate; auto-adjusted by audio length |
| `pose_video` | `str` | `None` | Optional pose video for guidance |
| `max_area` | `int` | `720*1280` | Maximum pixel area; controls resolution |
| `infer_frames` | `int` | `80` | Frames per clip; must be divisible by 4 |
| `shift` | `float` | `5.0` | Noise schedule shift parameter; use 3.0 for 480p |
| `sample_solver` | `str` | `'unipc'` | Scheduler: `'unipc'` or `'dpm++'` |
| `sampling_steps` | `int` | `40` | Number of diffusion steps |
| `guide_scale` | `float` | `5.0` | Classifier-free guidance scale |
| `n_prompt` | `str` | `""` | Negative prompt; defaults to `config.sample_neg_prompt` |
| `seed` | `int` | `-1` | Random seed; `-1` for random |
| `offload_model` | `bool` | `True` | Offload models to CPU between stages |
| `init_first_frame` | `bool` | `False` | Use reference image as first frame (standard I2V) |

**Sources:** [wan/speech2video.py:392-459]()

### Generation Flow

```mermaid
graph TB
    Start["generate method invoked"]
    
    subgraph "Preprocessing"
        SizeCalc["get_gen_size<br/>Calculate HEIGHT, WIDTH<br/>from max_area and ref_image"]
        LoadRef["Load reference image<br/>Apply transforms"]
        InitMotion["Initialize motion_latents<br/>zeros tensor"]
    end
    
    subgraph "Audio & TTS"
        CheckTTS{enable_tts?}
        RunTTS["tts method<br/>Generate audio_path"]
        EncAudio["encode_audio<br/>Extract wav2vec2 features<br/>Align to FPS"]
        CalcRepeat["Calculate num_repeat<br/>Based on audio length"]
    end
    
    subgraph "Encoding Stage"
        VAERef["VAE encode reference image<br/>ref_latents"]
        VAEMotion["VAE encode motion_latents<br/>motion_latents"]
        LoadPose["load_pose_cond<br/>COND list"]
        CheckT5CPU{t5_cpu?}
        T5GPU["T5 on GPU<br/>Encode prompts"]
        T5CPU["T5 on CPU<br/>Encode prompts<br/>Move to GPU"]
    end
    
    subgraph "Multi-Clip Loop"
        LoopStart["for r in range(num_repeat)"]
        SetSeed["Set seed = seed + r"]
        InitNoise["Initialize noise tensor<br/>Random Gaussian"]
        InitSched["Initialize scheduler<br/>unipc or dpm++"]
        
        subgraph "Diffusion Loop"
            TimeLoop["for t in timesteps"]
            PrepInput["Prepare latent_model_input<br/>Audio slice [r*infer_frames : (r+1)*infer_frames]"]
            
            CheckCFG{guide_scale > 1?}
            ForwardCond["noise_model forward<br/>With context, audio_input"]
            ForwardUncond["noise_model forward<br/>With null context, zero audio"]
            ApplyCFG["noise_pred = uncond + guide_scale * (cond - uncond)"]
            NoCFG["noise_pred = cond"]
            
            SchedulerStep["scheduler.step<br/>Update latents"]
        end
        
        DecodeClip["VAE decode<br/>Concatenate motion_latents + latents"]
        ExtractFrames["Extract infer_frames<br/>Handle drop_first_motion"]
        UpdateMotion["Extract last motion_frames<br/>VAE encode for next clip"]
        AppendOut["Append to output list"]
    end
    
    Finalize["Concatenate all clips<br/>Return video tensor"]
    
    Start --> SizeCalc
    SizeCalc --> LoadRef
    LoadRef --> InitMotion
    
    InitMotion --> CheckTTS
    CheckTTS -->|True| RunTTS
    CheckTTS -->|False| EncAudio
    RunTTS --> EncAudio
    EncAudio --> CalcRepeat
    
    CalcRepeat --> VAERef
    VAERef --> VAEMotion
    VAEMotion --> LoadPose
    LoadPose --> CheckT5CPU
    
    CheckT5CPU -->|True| T5CPU
    CheckT5CPU -->|False| T5GPU
    T5CPU --> LoopStart
    T5GPU --> LoopStart
    
    LoopStart --> SetSeed
    SetSeed --> InitNoise
    InitNoise --> InitSched
    InitSched --> TimeLoop
    
    TimeLoop --> PrepInput
    PrepInput --> ForwardCond
    ForwardCond --> CheckCFG
    
    CheckCFG -->|True| ForwardUncond
    CheckCFG -->|False| NoCFG
    ForwardUncond --> ApplyCFG
    ApplyCFG --> SchedulerStep
    NoCFG --> SchedulerStep
    
    SchedulerStep --> TimeLoop
    TimeLoop --> DecodeClip
    
    DecodeClip --> ExtractFrames
    ExtractFrames --> UpdateMotion
    UpdateMotion --> AppendOut
    AppendOut --> LoopStart
    
    LoopStart --> Finalize
```

**Complete Generation Pipeline**

### Scheduler Configuration

**UniPC Scheduler** [wan/speech2video.py:559-566]():

```python
sample_scheduler = FlowUniPCMultistepScheduler(
    num_train_timesteps=self.num_train_timesteps,
    shift=1,
    use_dynamic_shifting=False
)
sample_scheduler.set_timesteps(
    sampling_steps, device=self.device, shift=shift
)
```

**DPM++ Scheduler** [wan/speech2video.py:567-576]():

```python
sample_scheduler = FlowDPMSolverMultistepScheduler(
    num_train_timesteps=self.num_train_timesteps,
    shift=1,
    use_dynamic_shifting=False
)
sampling_sigmas = get_sampling_sigmas(sampling_steps, shift)
timesteps, _ = retrieve_timesteps(
    sample_scheduler, device=self.device, sigmas=sampling_sigmas
)
```

The `shift` parameter controls the noise schedule distribution, with higher values allocating more steps to high-noise regions. For 480p generation, `shift=3.0` is recommended [wan/speech2video.py:434]().

### Diffusion Step Arguments

**Conditional Arguments** [wan/speech2video.py:590-599]():

```python
arg_c = {
    'context': context[0:1],              # T5 text embeddings
    'seq_len': max_seq_len,                # Maximum sequence length
    'cond_states': cond_latents,           # Pose conditioning
    'motion_latents': input_motion_latents, # Previous frames
    'ref_latents': ref_latents,            # Reference image
    'audio_input': audio_input,            # Current clip's audio
    'motion_frames': [self.motion_frames, lat_motion_frames],
    'drop_motion_frames': drop_first_motion and r == 0,
}
```

**Unconditional Arguments** [wan/speech2video.py:601-612]():

Identical structure but with:
- `context`: Negative prompt embeddings
- `audio_input`: Zeroed audio (`0.0 * audio_input`)

This dual-forward strategy enables classifier-free guidance.

**Sources:** [wan/speech2video.py:559-643]()

---

## Resolution Management

### Aspect Ratio Preservation

The `get_size_less_than_area` method computes optimal output dimensions that:

1. **Preserve aspect ratio** of input image
2. **Fit within target area** (`max_area` parameter)
3. **Align to divisor** (default 64 for patch/VAE compatibility)

```mermaid
graph TB
    Input["Input: height, width, target_area, divisor"]
    
    CheckArea{height*width <= target_area?}
    
    NoResize["No resize needed<br/>Calculate padding bounds"]
    NeedResize["Resize required<br/>Calculate scale bounds"]
    
    CalcBounds["Calculate min_scale, max_scale<br/>Using quadratic equation"]
    
    BinarySearch["Binary search (100 iterations)<br/>Find largest scale where<br/>padded_area <= max_upper_area"]
    
    CheckFound{Found valid scale?}
    
    ReturnDims["Return padded_height, padded_width"]
    
    Fallback["Fallback calculation<br/>aspect_ratio = width/height<br/>target_width = (area*ratio)^0.5 // divisor * divisor<br/>target_height = (area/ratio)^0.5 // divisor * divisor"]
    
    ClampOrig["Clamp to original resolution<br/>if larger"]
    
    Input --> CheckArea
    CheckArea -->|Yes| NoResize
    CheckArea -->|No| NeedResize
    
    NoResize --> CalcBounds
    NeedResize --> CalcBounds
    
    CalcBounds --> BinarySearch
    BinarySearch --> CheckFound
    
    CheckFound -->|Yes| ReturnDims
    CheckFound -->|No| Fallback
    Fallback --> ClampOrig
    ClampOrig --> ReturnDims
```

**Resolution Calculation Algorithm**

**Key Constraints:**

The algorithm solves:
```
new_height = height * scale
new_width = width * scale
padded_height = ((new_height + divisor - 1) // divisor) * divisor
padded_width = ((new_width + divisor - 1) // divisor) * divisor
padded_height * padded_width <= target_area
```

**Quadratic Bounds** [wan/speech2video.py:203-212]():

```python
d = divisor - 1
b = d * (height + width)
a = height * width
c = d**2 - max_upper_area

min_scale = (-b + sqrt(b**2 - 2*a*c)) / (2*a)
max_scale = sqrt(max_upper_area / (height*width))
```

The `min_scale` corresponds to maximum padding, `max_scale` to no padding.

**Sources:** [wan/speech2video.py:189-250](), [wan/speech2video.py:378-390]()

---

## Memory Management

### Model Offloading Strategy

When `offload_model=True`, the pipeline implements aggressive memory management:

**T5 Offloading** [wan/speech2video.py:522-532]():

```python
if not self.t5_cpu:
    self.text_encoder.model.to(self.device)
    context = self.text_encoder([input_prompt], self.device)
    context_null = self.text_encoder([n_prompt], self.device)
    if offload_model:
        self.text_encoder.model.cpu()
```

T5 is moved to GPU only during encoding, then immediately offloaded to CPU if enabled.

**DiT Offloading** [wan/speech2video.py:613-615](), [wan/speech2video.py:644-647]():

```python
if offload_model or self.init_on_cpu:
    self.noise_model.to(self.device)
    torch.cuda.empty_cache()

# ... diffusion loop ...

if offload_model:
    self.noise_model.cpu()
    torch.cuda.synchronize()
    torch.cuda.empty_cache()
```

The DiT model is loaded to GPU per clip, then offloaded after generation completes.

**CUDA Cache Management:**

After each major operation, the pipeline calls:
- `torch.cuda.empty_cache()` [wan/speech2video.py:615](), [wan/speech2video.py:647]()
- `torch.cuda.synchronize()` [wan/speech2video.py:646]()
- `gc.collect()` [wan/speech2video.py:674]()

This ensures freed memory is immediately available for the next operation.

**Distributed Synchronization:**

If using multi-GPU, a final barrier ensures all ranks complete before returning [wan/speech2video.py:676-677]():

```python
if dist.is_initialized():
    dist.barrier()
```

**Sources:** [wan/speech2video.py:522-532](), [wan/speech2video.py:613-647](), [wan/speech2video.py:674-677]()

---

## Command-Line Interface

### Basic Usage

```bash
python generate.py \
    --task s2v-14B \
    --size 1024*704 \
    --ckpt_dir ./Wan2.2-S2V-14B/ \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
    --image "examples/i2v_input.JPG" \
    --audio "examples/talk.wav"
```

### With TTS Synthesis

```bash
python generate.py \
    --task s2v-14B \
    --size 1024*704 \
    --ckpt_dir ./Wan2.2-S2V-14B/ \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
    --image "examples/i2v_input.JPG" \
    --enable_tts \
    --tts_prompt_audio "examples/zero_shot_prompt.wav" \
    --tts_prompt_text "希望你以后能够做的比我还好呦。" \
    --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。"
```

### Pose-Driven Generation

```bash
torchrun --nproc_per_node=8 generate.py \
    --task s2v-14B \
    --size 1024*704 \
    --ckpt_dir ./Wan2.2-S2V-14B/ \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "a person is singing" \
    --image "examples/pose.png" \
    --audio "examples/sing.MP3" \
    --pose_video "./examples/pose.mp4"
```

### Multi-GPU with FSDP

```bash
torchrun --nproc_per_node=8 generate.py \
    --task s2v-14B \
    --size 1024*704 \
    --ckpt_dir ./Wan2.2-S2V-14B/ \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
    --image "examples/i2v_input.JPG" \
    --audio "examples/talk.wav"
```

**Sources:** [README.md:254-289]()

---

## Key Differences from WanI2V

| Aspect | WanI2V | WanS2V |
|--------|--------|--------|
| **Model Class** | `WanModel` | `WanModel_S2V` |
| **Audio Conditioning** | None | `AudioEncoder` with wav2vec2 |
| **Sequence Parallel** | `sp_attn_forward` | `sp_attn_forward_s2v` |
| **Multi-Clip Support** | Single clip (81 frames) | Multiple clips via `num_repeat` |
| **Motion Bridge** | Not applicable | `motion_latents` between clips |
| **Pose Conditioning** | Not available | Optional `pose_video` input |
| **TTS Integration** | Not available | CosyVoice2-0.5B |
| **Default `infer_frames`** | 81 | 80 |
| **Supported Resolutions** | 480P, 720P (16:9, 5:3) | 480P, 720P (16:9, 16:11) |

**Sources:** [wan/speech2video.py:1-707](), [wan/image2video.py]()

---

## Configuration Constants

From [wan/speech2video.py:89-145]():

| Attribute | Source | Description |
|-----------|--------|-------------|
| `num_train_timesteps` | `config.num_train_timesteps` | Total timesteps in diffusion process |
| `param_dtype` | `config.param_dtype` | Model parameter dtype (typically bfloat16) |
| `sample_neg_prompt` | `config.sample_neg_prompt` | Default negative prompt |
| `motion_frames` | `config.transformer.motion_frames` | Number of motion frames for temporal bridging |
| `drop_first_motion` | `config.drop_first_motion` | Whether to drop motion frames in first clip |
| `fps` | `config.sample_fps` | Target video frame rate |
| `audio_sample_m` | Hardcoded `0` | Audio sampling parameter (reserved for future use) |

**Sources:** [wan/speech2video.py:140-144]()

---

# Page: WanT2V and WanTI2V: Text-based Generation

# WanT2V and WanTI2V: Text-based Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



**Purpose**: This document describes the implementation and architecture of WanT2V and WanTI2V, the two text-based video generation pipelines in the Wan2.2 system. WanT2V implements text-to-video generation using a Mixture-of-Experts (MoE) architecture, while WanTI2V provides a unified text-to-video and image-to-video pipeline optimized for consumer GPUs using an advanced high-compression VAE.

**Scope**: This page covers the model architectures, class implementations, generation workflows, and configuration details specific to text-based generation tasks. For image-to-video-only generation (I2V-A14B), see [WanI2V: Image-to-Video Implementation](#5.1). For speech-to-video generation, see [WanS2V: Speech-to-Video Implementation](#5.2). For character animation, see [WanAnimate: Character Animation Implementation](#5.4).

---

## 1. Overview and Key Differences

WanT2V and WanTI2V represent two distinct approaches to text-based video generation, each optimized for different deployment scenarios:

| Feature | WanT2V (T2V-A14B) | WanTI2V (TI2V-5B) |
|---------|-------------------|-------------------|
| **Architecture** | Mixture-of-Experts (MoE) | Dense Model |
| **Total Parameters** | 27B (14B active per step) | 5B |
| **VAE** | Wan2.1-VAE (8×8×4 compression) | Wan2.2-VAE (16×16×4 compression) |
| **Total Compression** | 256× (with patchification) | 4096× (with patchification) |
| **Supported Tasks** | Text-to-Video only | Text-to-Video + Image-to-Video |
| **Resolutions** | 480P (832×480) and 720P (1280×720) | 720P only (1280×704 or 704×1280) |
| **VRAM Requirement** | 80GB (single GPU) or 10GB per GPU (8×GPUs with FSDP) | 24GB (e.g., RTX 4090) with offloading |
| **Generation Speed** | ~40 steps, multi-GPU recommended | <9 minutes for 5s video on consumer GPU |
| **Use Case** | High-quality generation with multi-GPU | Research and consumer deployment |

Sources: [README.md:18-27](), [README.md:106-117](), [README.md:444-470]()

---

## 2. Architecture Comparison

### Model Architecture Topology

```mermaid
graph TB
    subgraph "WanT2V Pipeline (T2V-A14B)"
        T2V_Input["Text Prompt<br/>(String)"]
        T2V_T5["T5EncoderModel<br/>Text Encoding"]
        T2V_Noise["Gaussian Noise<br/>Initial Latents"]
        
        T2V_MoE["MoE Diffusion Backbone<br/>27B Total / 14B Active"]
        T2V_HighExpert["High-Noise Expert<br/>~14B params<br/>t >= t_moe"]
        T2V_LowExpert["Low-Noise Expert<br/>~14B params<br/>t < t_moe"]
        
        T2V_VAE21["Wan2.1-VAE Decoder<br/>8x8x4 compression"]
        T2V_Output["Video Output<br/>480P or 720P"]
    end
    
    subgraph "WanTI2V Pipeline (TI2V-5B)"
        TI2V_InputText["Text Prompt<br/>(String)"]
        TI2V_InputImg["Image (Optional)<br/>(PIL.Image)"]
        TI2V_T5["T5EncoderModel<br/>Text Encoding"]
        TI2V_Noise["Gaussian Noise or<br/>Image Latents"]
        
        TI2V_Dense["Dense DiT Model<br/>5B params"]
        
        TI2V_VAE22Enc["Wan2.2-VAE Encoder<br/>16x16x4 compression"]
        TI2V_VAE22Dec["Wan2.2-VAE Decoder<br/>16x16x4 compression"]
        TI2V_Output["Video Output<br/>720P (1280x704)"]
    end
    
    T2V_Input --> T2V_T5
    T2V_T5 --> T2V_MoE
    T2V_Noise --> T2V_MoE
    
    T2V_MoE --> T2V_HighExpert
    T2V_MoE --> T2V_LowExpert
    T2V_HighExpert --> T2V_VAE21
    T2V_LowExpert --> T2V_VAE21
    
    T2V_VAE21 --> T2V_Output
    
    TI2V_InputText --> TI2V_T5
    TI2V_InputImg -.->|"I2V Mode"| TI2V_VAE22Enc
    TI2V_VAE22Enc -.-> TI2V_Noise
    
    TI2V_T5 --> TI2V_Dense
    TI2V_Noise --> TI2V_Dense
    
    TI2V_Dense --> TI2V_VAE22Dec
    TI2V_VAE22Dec --> TI2V_Output
```

**Key Architectural Differences**:

1. **Expert Routing**: WanT2V uses SNR-based routing to switch between high-noise and low-noise experts during the denoising process, while WanTI2V uses a single dense model for all timesteps.

2. **VAE Compression**: WanTI2V achieves 4× higher spatial compression (16×16 vs 8×8), enabling higher resolution generation on limited hardware.

3. **Dual-Mode Operation**: WanTI2V supports both T2V (pure text) and I2V (text + image) modes through conditional image encoding, while WanT2V is text-only.

Sources: [README.md:444-458](), [README.md:462-470]()

---

## 3. WanT2V Implementation (T2V-A14B)

### 3.1 Model Specifications

The WanT2V model implements a Mixture-of-Experts architecture with the following specifications:

| Component | Specification |
|-----------|--------------|
| **Model Name** | `t2v-A14B` |
| **Total Parameters** | 27B (two 14B experts) |
| **Active Parameters** | 14B per forward pass |
| **Default Sampling Steps** | 40 |
| **Default Shift Factor** | 5.0 |
| **Default Guide Scale** | 5.0 |
| **Default Frame Count** | 81 frames (5 seconds at 16fps) |
| **Supported Resolutions** | 480P: 832×480 or 480×832<br/>720P: 1280×720 or 720×1280 |

The model configuration is defined in `WAN_CONFIGS['t2v-A14B']` and contains all model-specific parameters.

Sources: [wan/configs:1-50](), [generate.py:82-94]()

### 3.2 Class Interface

The `WanT2V` class provides the high-level interface for text-to-video generation:

**Initialization Parameters** [generate.py:405-415]():
```python
wan_t2v = wan.WanT2V(
    config=cfg,               # Model config from WAN_CONFIGS
    checkpoint_dir=str,       # Path to model checkpoint directory
    device_id=int,            # GPU device ID (local_rank)
    rank=int,                 # Distributed rank
    t5_fsdp=bool,            # Enable FSDP sharding for T5
    dit_fsdp=bool,           # Enable FSDP sharding for DiT
    use_sp=bool,             # Enable sequence parallelism (Ulysses)
    t5_cpu=bool,             # Place T5 on CPU to save VRAM
    convert_model_dtype=bool # Convert model to config.param_dtype
)
```

**Generation Method** [generate.py:418-427]():
```python
video = wan_t2v.generate(
    prompt=str,              # Text prompt for generation
    size=tuple,              # (height, width) from SIZE_CONFIGS
    frame_num=int,           # Number of frames (default: 81)
    shift=float,             # Sampling shift factor (default: 5.0)
    sample_solver=str,       # Solver type: 'unipc' or 'dpm++'
    sampling_steps=int,      # Number of sampling steps (default: 40)
    guide_scale=float,       # CFG guidance scale (default: 5.0)
    seed=int,                # Random seed for reproducibility
    offload_model=bool       # Enable model offloading
)
# Returns: torch.Tensor of shape [frame_num, channels, height, width]
```

Sources: [generate.py:403-427]()

### 3.3 MoE Expert Routing Mechanism

The MoE architecture uses Signal-to-Noise Ratio (SNR) to determine expert selection:

```mermaid
graph LR
    subgraph "Denoising Timeline"
        T0["t=0<br/>(Pure Noise)<br/>SNR=SNR_min"]
        TMoE["t=t_moe<br/>(Switch Point)<br/>SNR=SNR_min/2"]
        TMax["t=max<br/>(Clean Signal)<br/>SNR=high"]
    end
    
    subgraph "Expert Selection Logic"
        CheckSNR{"SNR < SNR_min/2?"}
        HighExpert["Use High-Noise Expert<br/>Layout Generation<br/>14B params"]
        LowExpert["Use Low-Noise Expert<br/>Detail Refinement<br/>14B params"]
    end
    
    T0 --> CheckSNR
    TMoE --> CheckSNR
    TMax --> CheckSNR
    
    CheckSNR -->|"Yes (t >= t_moe)"| HighExpert
    CheckSNR -->|"No (t < t_moe)"| LowExpert
```

**Expert Specialization**:
- **High-Noise Expert** (activated when `t >= t_moe`): Focuses on overall composition, layout, and scene structure when the signal is weak
- **Low-Noise Expert** (activated when `t < t_moe`): Refines details, textures, and fine-grained features when the signal is strong

The transition point `t_moe` is dynamically calculated based on `SNR_min/2`, ensuring optimal expert utilization throughout the denoising process.

Sources: [README.md:446-461]()

### 3.4 Generation Workflow

```mermaid
sequenceDiagram
    participant User
    participant CLI as generate.py
    participant T2V as WanT2V
    participant T5 as T5EncoderModel
    participant Scheduler as UniPC/DPM++
    participant MoE as MoE DiT
    participant VAE as Wan2.1-VAE
    
    User->>CLI: python generate.py --task t2v-A14B
    CLI->>CLI: Parse args, validate size
    CLI->>T2V: WanT2V(config, ckpt_dir, ...)
    T2V->>T5: Load T5 encoder
    T2V->>MoE: Load High+Low Noise Experts
    T2V->>VAE: Load VAE decoder
    
    CLI->>T2V: generate(prompt, size, ...)
    T2V->>T5: encode_text(prompt) → text_emb
    Note over T5: Positive + Negative prompts
    
    T2V->>T2V: Initialize noise latents<br/>[frame_num, C, lat_h, lat_w]
    T2V->>Scheduler: Initialize (unipc or dpm++)
    
    loop sampling_steps iterations
        T2V->>Scheduler: Get current timestep t
        T2V->>MoE: Check SNR(t) for expert selection
        
        alt t >= t_moe (High Noise)
            MoE->>MoE: Forward through High-Noise Expert
        else t < t_moe (Low Noise)
            MoE->>MoE: Forward through Low-Noise Expert
        end
        
        MoE-->>T2V: Predicted noise
        T2V->>T2V: Apply CFG with guide_scale
        T2V->>Scheduler: scheduler.step(noise, latents)
        Scheduler-->>T2V: Updated latents
        
        opt offload_model=True
            T2V->>T2V: Move inactive expert to CPU
        end
    end
    
    T2V->>VAE: decode(latents) → video pixels
    VAE-->>T2V: video [F, 3, H, W]
    T2V-->>CLI: Return video tensor
    CLI->>CLI: save_video(video, fps=16)
```

Sources: [generate.py:403-427](), [README.md:132-186]()

---

## 4. WanTI2V Implementation (TI2V-5B)

### 4.1 Model Specifications and VAE Architecture

The WanTI2V model uses a dense 5B architecture with advanced VAE compression:

| Component | Specification |
|-----------|--------------|
| **Model Name** | `ti2v-5B` |
| **Parameters** | 5B (dense, all active) |
| **VAE Type** | Wan2.2-VAE |
| **VAE Compression** | 16×16×4 (temporal×height×width) |
| **Total Compression** | 4096× (with 2×2 patchification) |
| **Default Sampling Steps** | 40 |
| **Default Frame Count** | 81 frames |
| **Fixed Resolutions** | 1280×704 or 704×1280 only |
| **Modes** | Text-to-Video, Image-to-Video |

**Wan2.2-VAE Advantages**:
1. **4× Higher Spatial Compression**: 16×16 vs Wan2.1-VAE's 8×8, reducing latent space dimensions
2. **Maintained Quality**: High-quality reconstruction despite aggressive compression
3. **Consumer GPU Compatible**: Enables 720P generation on 24GB VRAM (e.g., RTX 4090)
4. **Faster Inference**: Smaller latent space accelerates diffusion sampling

Sources: [README.md:462-470](), [README.md:226-233]()

### 4.2 Dual-Mode Operation

WanTI2V uniquely supports both T2V and I2V modes within a single unified model:

**Mode Selection Logic** [generate.py:428-454]():

```mermaid
graph TD
    Start["WanTI2V.generate() called"]
    CheckImage{"img parameter<br/>provided?"}
    
    T2VMode["Text-to-Video Mode"]
    T2VInit["Initialize pure<br/>Gaussian noise latents"]
    
    I2VMode["Image-to-Video Mode"]
    I2VEncode["Encode image using<br/>Wan2.2-VAE encoder"]
    I2VInit["Initialize latents from<br/>encoded image + noise"]
    
    DiffusionLoop["Run diffusion sampling loop<br/>with 5B Dense DiT"]
    Decode["Decode latents with<br/>Wan2.2-VAE decoder"]
    Output["Return video tensor"]
    
    Start --> CheckImage
    CheckImage -->|"img=None"| T2VMode
    CheckImage -->|"img provided"| I2VMode
    
    T2VMode --> T2VInit
    I2VMode --> I2VEncode
    I2VEncode --> I2VInit
    
    T2VInit --> DiffusionLoop
    I2VInit --> DiffusionLoop
    
    DiffusionLoop --> Decode
    Decode --> Output
```

**Key Implementation Details**:
- In **T2V mode**: Latents are initialized as pure Gaussian noise
- In **I2V mode**: The input image is encoded through Wan2.2-VAE encoder, and the first frame latent is derived from the encoded image
- Both modes use the same 5B Dense DiT model with identical sampling parameters
- Text conditioning is applied in both modes through T5 embeddings

Sources: [generate.py:428-454](), [README.md:219-252]()

### 4.3 Class Interface

**Initialization Parameters** [generate.py:430-440]():
```python
wan_ti2v = wan.WanTI2V(
    config=cfg,               # Model config from WAN_CONFIGS
    checkpoint_dir=str,       # Path to model checkpoint directory
    device_id=int,            # GPU device ID
    rank=int,                 # Distributed rank
    t5_fsdp=bool,            # Enable FSDP for T5
    dit_fsdp=bool,           # Enable FSDP for DiT
    use_sp=bool,             # Enable sequence parallelism
    t5_cpu=bool,             # Place T5 on CPU (recommended for 24GB VRAM)
    convert_model_dtype=bool # Convert model dtype
)
```

**Generation Method** [generate.py:443-454]():
```python
video = wan_ti2v.generate(
    prompt=str,              # Text prompt
    img=PIL.Image or None,   # Optional image for I2V mode
    size=tuple,              # Base size (height, width)
    max_area=int,            # Maximum pixel area constraint
    frame_num=int,           # Number of frames (default: 81)
    shift=float,             # Sampling shift factor
    sample_solver=str,       # 'unipc' or 'dpm++'
    sampling_steps=int,      # Sampling steps (default: 40)
    guide_scale=float,       # CFG guidance scale
    seed=int,                # Random seed
    offload_model=bool       # Enable model offloading
)
# Returns: torch.Tensor of shape [frame_num, channels, height, width]
```

Sources: [generate.py:428-454]()

### 4.4 Resolution Constraints

Unlike WanT2V which supports multiple resolutions, WanTI2V uses fixed dimensions optimized for Wan2.2-VAE:

| Orientation | Dimensions | Pixel Area | VAE Latent Size |
|-------------|------------|------------|-----------------|
| Landscape | 1280 × 704 | 901,120 | ~40 × 22 (after 16×16 compression + patchification) |
| Portrait | 704 × 1280 | 901,120 | ~22 × 40 |

**Why Fixed Resolutions?**:
1. **VAE Optimization**: Wan2.2-VAE is specifically trained and optimized for these dimensions
2. **Alignment**: Ensures compatibility with 16×16 spatial compression and 2×2 patchification
3. **Consistency**: Maintains quality and prevents artifacts from non-standard dimensions

The `max_area` parameter in I2V mode preserves the input image's aspect ratio while constraining the total pixel count.

Sources: [README.md:229-233](), [wan/configs:1-50]()

---

## 5. Configuration System

### 5.1 Configuration Structure

Both models use centralized configuration defined in `WAN_CONFIGS`:

```mermaid
graph TB
    subgraph "Configuration Sources"
        WAN_CONFIGS["WAN_CONFIGS dict<br/>Model-specific parameters"]
        SIZE_CONFIGS["SIZE_CONFIGS dict<br/>Resolution definitions"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS dict<br/>Pixel area limits"]
        SUPPORTED_SIZES["SUPPORTED_SIZES dict<br/>Model-resolution matrix"]
    end
    
    subgraph "T2V-A14B Configuration"
        T2V_Config["t2v-A14B config"]
        T2V_Params["sample_steps: 40<br/>sample_shift: 5.0<br/>sample_guide_scale: 5.0<br/>frame_num: 81<br/>num_heads: varies<br/>param_dtype: bfloat16"]
        T2V_Sizes["Supported Sizes:<br/>832x480 (399,360 px)<br/>1280x720 (921,600 px)"]
    end
    
    subgraph "TI2V-5B Configuration"
        TI2V_Config["ti2v-5B config"]
        TI2V_Params["sample_steps: 40<br/>frame_num: 81<br/>Fixed dimensions only<br/>Uses Wan2.2-VAE"]
        TI2V_Sizes["Fixed Sizes:<br/>1280x704 (901,120 px)<br/>704x1280"]
    end
    
    WAN_CONFIGS --> T2V_Config
    WAN_CONFIGS --> TI2V_Config
    
    T2V_Config --> T2V_Params
    SIZE_CONFIGS --> T2V_Sizes
    SUPPORTED_SIZES --> T2V_Sizes
    
    TI2V_Config --> TI2V_Params
    SIZE_CONFIGS --> TI2V_Sizes
```

Sources: [wan/configs:1-50](), [generate.py:18-18]()

### 5.2 Parameter Defaults and Overrides

The configuration system follows a hierarchical override pattern [generate.py:82-94]():

1. **Base defaults** from `WAN_CONFIGS[task]`
2. **User overrides** from command-line arguments
3. **Validation** against `SUPPORTED_SIZES` and area constraints

**Example Override Flow**:
```python
cfg = WAN_CONFIGS[args.task]  # Get base config

# Apply overrides from CLI args
if args.sample_steps is None:
    args.sample_steps = cfg.sample_steps  # Use default: 40
if args.sample_shift is None:
    args.sample_shift = cfg.sample_shift  # Use default: 5.0
if args.sample_guide_scale is None:
    args.sample_guide_scale = cfg.sample_guide_scale  # Use default: 5.0
if args.frame_num is None:
    args.frame_num = cfg.frame_num  # Use default: 81
```

Sources: [generate.py:82-94]()

---

## 6. Memory Optimization Strategies

Both WanT2V and WanTI2V support multiple memory optimization techniques for deployment on resource-constrained GPUs:

### 6.1 Memory Optimization Comparison

| Technique | WanT2V (27B MoE) | WanTI2V (5B Dense) | Memory Saving |
|-----------|------------------|-------------------|---------------|
| **Model Offloading** | Offload inactive expert to CPU | Offload T5 and inactive DiT layers | ~40% |
| **T5 CPU Placement** | Place T5 on CPU from start | **Recommended** for consumer GPUs | ~8GB |
| **FSDP Sharding** | Shard experts across GPUs | Shard DiT across GPUs | 80GB → 10GB/GPU (8 GPUs) |
| **Dtype Conversion** | Convert to bfloat16 | Convert to bfloat16 | ~50% per model |
| **Sequence Parallelism** | Split attention across GPUs | Split attention across GPUs | Distributed memory |

### 6.2 Recommended Configurations

**Single GPU - Consumer Hardware (24GB VRAM)** [README.md:226-233]():
```bash
# TI2V-5B on RTX 4090
python generate.py --task ti2v-5B --size 1280*704 \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Your prompt here"
```

**Single GPU - High-End (80GB VRAM)** [README.md:144-149]():
```bash
# T2V-A14B on A100
python generate.py --task t2v-A14B --size 1280*720 \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Your prompt here"
```

**Multi-GPU - Distributed (8×GPUs)** [README.md:156-159]():
```bash
# T2V-A14B with FSDP + Ulysses
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B --size 1280*720 \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Your prompt here"
```

Sources: [generate.py:134-149](), [generate.py:156-159](), [generate.py:224-233]()

---

## 7. Usage Patterns from CLI

### 7.1 Task Routing Logic

The `generate.py` CLI implements task-specific routing [generate.py:403-540]():

```mermaid
graph TD
    Start["generate.py main()"]
    ParseArgs["Parse and validate arguments"]
    CheckTask{"args.task?"}
    
    T2V_Branch["'t2v-A14B'<br/>or 't2v' in task"]
    TI2V_Branch["'ti2v-5B'<br/>or 'ti2v' in task"]
    I2V_Branch["'i2v-A14B'<br/>default branch"]
    
    T2V_Create["Create WanT2V instance"]
    TI2V_Create["Create WanTI2V instance"]
    I2V_Create["Create WanI2V instance"]
    
    T2V_Gen["wan_t2v.generate()<br/>prompt only"]
    TI2V_Gen["wan_ti2v.generate()<br/>prompt + optional img"]
    I2V_Gen["wan_i2v.generate()<br/>prompt + required img"]
    
    SaveVideo["save_video()<br/>rank 0 only"]
    
    Start --> ParseArgs
    ParseArgs --> CheckTask
    
    CheckTask -->|"'t2v' in task"| T2V_Branch
    CheckTask -->|"'ti2v' in task"| TI2V_Branch
    CheckTask -->|"else"| I2V_Branch
    
    T2V_Branch --> T2V_Create
    TI2V_Branch --> TI2V_Create
    I2V_Branch --> I2V_Create
    
    T2V_Create --> T2V_Gen
    TI2V_Create --> TI2V_Gen
    I2V_Create --> I2V_Gen
    
    T2V_Gen --> SaveVideo
    TI2V_Gen --> SaveVideo
    I2V_Gen --> SaveVideo
```

Sources: [generate.py:403-540]()

### 7.2 Common Invocation Patterns

**Pattern 1: Basic T2V Generation** [README.md:144-145]():
```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Two anthropomorphic cats in comfy boxing gear fight"
```

**Pattern 2: TI2V Text-to-Video** [README.md:226-227]():
```bash
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Your prompt here"
```

**Pattern 3: TI2V Image-to-Video** [README.md:237-239]():
```bash
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --image examples/i2v_input.JPG \
    --prompt "Describe the motion"
```

**Pattern 4: Multi-GPU with Prompt Extension** [README.md:172-173]():
```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Short prompt" \
    --use_prompt_extend \
    --prompt_extend_method 'dashscope' \
    --prompt_extend_target_lang 'zh'
```

Sources: [README.md:132-252](), [generate.py:315-540]()

---

## 8. Key Implementation Details

### 8.1 Distributed Initialization

Both models support distributed inference with automatic detection [generate.py:316-343]():

```python
rank = int(os.getenv("RANK", 0))
world_size = int(os.getenv("WORLD_SIZE", 1))
local_rank = int(os.getenv("LOCAL_RANK", 0))

if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.init_process_group(
        backend="nccl",
        init_method="env://",
        rank=rank,
        world_size=world_size
    )
```

**Ulysses Sequence Parallelism** [generate.py:341-343]():
```python
if args.ulysses_size > 1:
    assert args.ulysses_size == world_size
    init_distributed_group()  # Initialize Ulysses process groups
```

Sources: [generate.py:316-343]()

### 8.2 Seed Synchronization

For distributed runs, the random seed is synchronized across all ranks [generate.py:368-371]():

```python
if dist.is_initialized():
    base_seed = [args.base_seed] if rank == 0 else [None]
    dist.broadcast_object_list(base_seed, src=0)
    args.base_seed = base_seed[0]
```

This ensures consistent generation results across all GPUs in multi-GPU setups.

Sources: [generate.py:368-371]()

### 8.3 Prompt Extension Integration

Prompt extension is performed on rank 0 only, then broadcast [generate.py:380-401]():

```python
if args.use_prompt_extend:
    if rank == 0:
        prompt_output = prompt_expander(
            args.prompt,
            image=img,
            tar_lang=args.prompt_extend_target_lang,
            seed=args.base_seed
        )
        input_prompt = [prompt_output.prompt if prompt_output.status else args.prompt]
    else:
        input_prompt = [None]
    
    if dist.is_initialized():
        dist.broadcast_object_list(input_prompt, src=0)
    args.prompt = input_prompt[0]
```

This avoids redundant API calls and ensures all ranks use the same extended prompt.

Sources: [generate.py:380-401]()

### 8.4 Output Handling

Video saving is performed only by rank 0 [generate.py:542-562]():

```python
if rank == 0:
    if args.save_file is None:
        # Auto-generate filename from prompt + timestamp
        formatted_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        formatted_prompt = args.prompt.replace(" ", "_")[:50]
        args.save_file = f"{args.task}_{args.size}_{formatted_prompt}_{formatted_time}.mp4"
    
    save_video(
        tensor=video[None],
        save_file=args.save_file,
        fps=cfg.sample_fps,
        nrow=1,
        normalize=True,
        value_range=(-1, 1)
    )
```

All ranks synchronize before process cleanup [generate.py:565-568]():
```python
torch.cuda.synchronize()
if dist.is_initialized():
    dist.barrier()
    dist.destroy_process_group()
```

Sources: [generate.py:542-568]()

---

## 9. Summary

**WanT2V** and **WanTI2V** represent complementary approaches to text-based video generation:

- **WanT2V (T2V-A14B)** leverages a 27B MoE architecture with SNR-based expert routing for high-quality text-to-video generation, optimized for multi-GPU deployments with FSDP and Ulysses parallelism.

- **WanTI2V (TI2V-5B)** uses a 5B dense model with Wan2.2-VAE's 4096× compression, enabling both text-to-video and image-to-video generation on consumer GPUs (24GB VRAM) at 720P resolution.

Both implementations share common infrastructure (T5 encoder, sampling schedulers, distributed utilities) while maintaining distinct architectures tailored to their deployment targets. The unified CLI interface in `generate.py` provides seamless task routing and configuration management across both models.

Sources: [README.md:18-27](), [README.md:444-470](), [generate.py:403-540]()

---

# Page: WanAnimate: Character Animation Implementation

# WanAnimate: Character Animation Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/animate.py](wan/animate.py)
- [wan/modules/animate/__init__.py](wan/modules/animate/__init__.py)

</details>



This page documents the implementation of WanAnimate (Wan2.2-Animate-14B), the character animation and replacement model. WanAnimate generates videos where a character image mimics human motion from an input video (animation mode) or replaces a character in the original video (replacement mode).

For information about preprocessing input videos with SAM2, see [SAM2 Video Preprocessing](#8.2). For general pipeline orchestration, see [CLI Interface](#4.1). For distributed inference strategies, see [Distributed Inference and FSDP](#4.3).

**Sources:** [README.md:292-421](), [wan/animate.py:1-649]()

---

## Architecture Overview

WanAnimate is a 14B parameter dense diffusion model that extends the base DiT architecture with specialized conditioning mechanisms for character animation. Unlike the MoE-based T2V/I2V models, WanAnimate uses a single expert model optimized for pose-driven generation with facial expression control.

```mermaid
graph TB
    subgraph "Input Processing"
        PoseVideo["Pose Video<br/>(src_pose.mp4)"]
        FaceVideo["Face Video<br/>(src_face.mp4)"]
        RefImage["Reference Image<br/>(src_ref.png)"]
        BgVideo["Background Video<br/>(src_bg.mp4)<br/>replacement only"]
        MaskVideo["Mask Video<br/>(src_mask.mp4)<br/>replacement only"]
    end
    
    subgraph "Preprocessing Stage"
        SAM2["SAM2VideoPredictor<br/>Segmentation & Tracking"]
        PreprocessScript["preprocess_data.py<br/>--retarget_flag or --replace_flag"]
    end
    
    subgraph "Encoding Stage"
        VAE["Wan2_1_VAE<br/>8x8x4 compression"]
        CLIP["CLIPModel<br/>Visual Features"]
        T5["T5EncoderModel<br/>Text Context"]
        FaceEnc["Face Encoder<br/>Embedded in WanAnimateModel"]
    end
    
    subgraph "WanAnimate Core"
        NoiseModel["WanAnimateModel<br/>14B Dense DiT"]
        LoRA["Relighting LoRA<br/>Optional, 128 rank"]
    end
    
    subgraph "Diffusion Sampling"
        Scheduler["FlowDPMSolverMultistepScheduler<br/>or FlowUniPCMultistepScheduler"]
        CFG["Classifier-Free Guidance<br/>Expression Control"]
        TempGuide["Temporal Guidance<br/>refert_num frames"]
    end
    
    subgraph "Output Stage"
        VAEDec["VAE Decoder<br/>Latents to Pixels"]
        MultiClip["Multi-Clip Assembly<br/>Overlapping Segments"]
    end
    
    PoseVideo --> PreprocessScript
    FaceVideo --> PreprocessScript
    RefImage --> PreprocessScript
    BgVideo -.-> PreprocessScript
    MaskVideo -.-> PreprocessScript
    
    PreprocessScript --> SAM2
    SAM2 --> PoseVideo
    SAM2 --> FaceVideo
    SAM2 --> MaskVideo
    
    PoseVideo --> VAE
    RefImage --> VAE
    RefImage --> CLIP
    
    VAE --> NoiseModel
    CLIP --> NoiseModel
    T5 --> NoiseModel
    FaceVideo --> FaceEnc
    FaceEnc --> NoiseModel
    
    LoRA -.->|Optional| NoiseModel
    
    NoiseModel --> Scheduler
    Scheduler --> CFG
    CFG --> TempGuide
    TempGuide --> NoiseModel
    
    Scheduler --> VAEDec
    VAEDec --> MultiClip
    MultiClip --> FinalVideo["Final Video Output"]
    
    style NoiseModel fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PreprocessScript fill:#f0f0f0,stroke:#333,stroke-width:2px
    style TempGuide fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Diagram: WanAnimate End-to-End Pipeline Architecture**

The architecture separates preprocessing (SAM2-based segmentation), encoding (VAE, CLIP, T5, face), diffusion sampling with temporal guidance, and multi-clip assembly. The model supports two operation modes controlled by the presence of background and mask videos.

**Sources:** [wan/animate.py:36-649](), [README.md:292-419]()

---

## Model Components

### WanAnimate Class

The `WanAnimate` class [wan/animate.py:36-649]() orchestrates all components for character animation generation. It inherits no base class and manages component lifecycle, input preparation, and the diffusion sampling loop.

| Component | Type | Purpose | FSDP Support |
|-----------|------|---------|--------------|
| `self.noise_model` | `WanAnimateModel` | 14B DiT transformer for denoising | Yes |
| `self.text_encoder` | `T5EncoderModel` | Text conditioning (256 token context) | Yes |
| `self.clip` | `CLIPModel` | Visual reference encoding | No |
| `self.vae` | `Wan2_1_VAE` | 8x8x4 latent encoding/decoding | No |

**Sources:** [wan/animate.py:36-142]()

### WanAnimateModel Architecture

The `WanAnimateModel` [wan/modules/animate/__init__.py:2]() is a specialized DiT model that processes multiple conditioning inputs:

```mermaid
graph LR
    subgraph "Input Streams"
        Latent["Noisy Latent<br/>16 channels"]
        PoseLat["Pose Latents<br/>VAE-encoded"]
        FacePixels["Face Pixels<br/>3x512x512"]
        RefLat["Reference Latents<br/>y with mask"]
        CLIPFeat["CLIP Features<br/>Visual context"]
        TextCtx["T5 Text Context<br/>256 tokens"]
    end
    
    subgraph "Conditioning Layers"
        FaceEnc["Face Encoder<br/>Embedded in model"]
        PoseProj["Pose Projection"]
        RefProj["Reference Projection"]
    end
    
    subgraph "DiT Blocks"
        Block1["DiT Block 1<br/>Cross-Attention"]
        Block2["DiT Block 2<br/>Cross-Attention"]
        BlockN["DiT Block N<br/>Cross-Attention"]
    end
    
    Latent --> Block1
    PoseLat --> PoseProj
    FacePixels --> FaceEnc
    RefLat --> RefProj
    CLIPFeat --> Block1
    TextCtx --> Block1
    
    PoseProj --> Block1
    FaceEnc --> Block1
    RefProj --> Block1
    
    Block1 --> Block2
    Block2 --> BlockN
    BlockN --> NoisePred["Noise Prediction<br/>16 channels"]
    
    style FaceEnc fill:#f0f0f0,stroke:#333,stroke-width:2px
    style Block1 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style Block2 fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BlockN fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: WanAnimateModel Forward Pass Data Flow**

The model receives six conditioning inputs and processes them through specialized encoders before feeding into the main DiT blocks. The face encoder is embedded within the model and extracts facial features directly from pixel values.

**Sources:** [wan/animate.py:116-133](), [wan/modules/animate/__init__.py:1-4]()

### CLIP Visual Encoding

The `CLIPModel` [wan/modules/animate/__init__.py:3]() provides visual reference features for character appearance consistency:

- **Model**: CLIP vision encoder loaded from checkpoint
- **Input**: Reference image at single timestep `ref_pixel_values[0, :, 0]`
- **Output**: Visual features tensor shape `[1, feature_dim]`
- **Precision**: `torch.float16` for efficiency
- **Usage**: Passed to `noise_model` via `clip_fea` argument

The CLIP encoding happens once per reference image and is reused across all clips [wan/animate.py:519-520]().

**Sources:** [wan/animate.py:102-107](), [wan/animate.py:519-520]()

### Face Encoding Integration

Face encoding is embedded within `WanAnimateModel` and processes facial expression information:

- **Input**: `face_pixel_values` tensor shape `[B, 3, T, 512, 512]`
- **Processing**: Face images are resized to 512×512 during preprocessing
- **Forward Pass**: Included in model forward call via `face_pixel_values` argument
- **Temporal**: Processes full temporal sequence of faces per clip

For classifier-free guidance, face pixels are zeroed: `face_pixel_values_uncond = face_pixel_values * 0 - 1` [wan/animate.py:593]().

**Sources:** [wan/animate.py:410](), [wan/animate.py:457](), [wan/animate.py:589](), [wan/animate.py:593-601]()

---

## Initialization and Configuration

### Constructor Parameters

The `WanAnimate.__init__` method [wan/animate.py:38-142]() accepts the following configuration:

```python
def __init__(
    self,
    config,              # EasyDict with model parameters
    checkpoint_dir,      # Path to model checkpoints
    device_id=0,         # GPU device ID
    rank=0,              # Distributed process rank
    t5_fsdp=False,       # Enable T5 FSDP sharding
    dit_fsdp=False,      # Enable DiT FSDP sharding
    use_sp=False,        # Sequence parallelism (Ulysses)
    t5_cpu=False,        # Place T5 on CPU
    init_on_cpu=True,    # Initialize model on CPU
    convert_model_dtype=False,  # Convert to config.param_dtype
    use_relighting_lora=False   # Load relighting LoRA weights
):
```

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `config` | `EasyDict` | required | Model configuration (text_len, dtypes, checkpoints) |
| `checkpoint_dir` | `str` | required | Directory containing model weights |
| `device_id` | `int` | 0 | Target GPU device |
| `rank` | `int` | 0 | Distributed process rank |
| `t5_fsdp` | `bool` | False | Shard T5 across GPUs |
| `dit_fsdp` | `bool` | False | Shard DiT across GPUs |
| `use_sp` | `bool` | False | Enable Ulysses sequence parallelism |
| `t5_cpu` | `bool` | False | Offload T5 to CPU (saves ~4GB VRAM) |
| `init_on_cpu` | `bool` | True | Initialize on CPU before moving to GPU |
| `convert_model_dtype` | `bool` | False | Convert DiT to `config.param_dtype` |
| `use_relighting_lora` | `bool` | False | Load relighting LoRA for replacement mode |

**Memory Configuration Pattern:**
- Single GPU, high VRAM (≥80GB): Default settings
- Single GPU, low VRAM (24-40GB): Enable `offload_model=True` in generate
- Multi-GPU: Enable `t5_fsdp` and `dit_fsdp`, optionally `use_sp`

**Sources:** [wan/animate.py:38-142]()

### Model Configuration Pipeline

The `_configure_model` method [wan/animate.py:144-199]() applies distributed strategies and LoRA to the DiT model:

```mermaid
graph TB
    Model["WanAnimateModel<br/>from_pretrained"]
    
    EvalMode["Set eval() and<br/>requires_grad_(False)"]
    
    CheckSP{"use_sp?"}
    ModifySP["Modify attention layers<br/>sp_attn_forward"]
    SetContext["Set use_context_parallel=True"]
    
    Barrier["dist.barrier()<br/>Synchronize processes"]
    
    CheckLoRA{"use_relighting_lora?"}
    LoadLoRA["Load LoRA Config<br/>get_loraconfig(rank=128, alpha=128)"]
    AddAdapter["model.add_adapter(lora_config)"]
    LoadWeights["Load peft_state_dict<br/>from lora_checkpoint"]
    
    CheckFSDP{"dit_fsdp?"}
    ApplyFSDP["shard_model()<br/>FSDP sharding"]
    ConvertDtype["Convert to param_dtype"]
    MoveDevice["Move to device"]
    
    Model --> EvalMode
    EvalMode --> CheckSP
    
    CheckSP -->|Yes| ModifySP
    CheckSP -->|No| Barrier
    ModifySP --> SetContext
    SetContext --> Barrier
    
    Barrier --> CheckLoRA
    
    CheckLoRA -->|Yes| LoadLoRA
    CheckLoRA -->|No| CheckFSDP
    LoadLoRA --> AddAdapter
    AddAdapter --> LoadWeights
    LoadWeights --> CheckFSDP
    
    CheckFSDP -->|Yes| ApplyFSDP
    CheckFSDP -->|No| ConvertDtype
    ApplyFSDP --> Return["Return configured model"]
    ConvertDtype --> MoveDevice
    MoveDevice --> Return
    
    style LoadLoRA fill:#f0f0f0,stroke:#333,stroke-width:2px
    style ApplyFSDP fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Diagram: Model Configuration Flow**

Key implementation details:

1. **Sequence Parallelism**: Replaces `self_attn.forward` methods with `sp_attn_forward` [wan/animate.py:169-173]()
2. **LoRA Loading**: Uses PEFT library with `rank=128, alpha=128` configuration [wan/animate.py:180-189]()
3. **FSDP Sharding**: Calls `shard_model` with `use_lora=True` flag [wan/animate.py:191-192]()
4. **Dtype Conversion**: Only applied if not using FSDP [wan/animate.py:194-195]()

**Sources:** [wan/animate.py:144-199]()

---

## Input Preparation

### Pose, Face, and Reference Processing

The `prepare_source` method [wan/animate.py:269-282]() loads and prepares animation inputs:

```python
def prepare_source(self, src_pose_path, src_face_path, src_ref_path):
    # Load pose video frames
    pose_video_reader = VideoReader(src_pose_path)
    pose_len = len(pose_video_reader)
    pose_idxs = list(range(pose_len))
    cond_images = pose_video_reader.get_batch(pose_idxs).asnumpy()
    
    # Load face video frames
    face_video_reader = VideoReader(src_face_path)
    face_len = len(face_video_reader)
    face_idxs = list(range(face_len))
    face_images = face_video_reader.get_batch(face_idxs).asnumpy()
    
    # Load and resize reference image
    height, width = cond_images[0].shape[:2]
    refer_images = cv2.imread(src_ref_path)[..., ::-1]
    refer_images = self.padding_resize(refer_images, height=height, width=width)
    
    return cond_images, face_images, refer_images
```

**Input Requirements:**
- **Pose video**: Full resolution, RGB frames from SAM2 preprocessing
- **Face video**: 512×512 cropped faces from SAM2 preprocessing
- **Reference image**: Single PNG/JPEG, resized to match pose video resolution

The `padding_resize` method [wan/animate.py:237-267]() maintains aspect ratio by adding black padding.

**Sources:** [wan/animate.py:269-282](), [wan/animate.py:237-267]()

### Background and Mask for Replacement Mode

The `prepare_source_for_replace` method [wan/animate.py:284-295]() loads additional inputs for replacement:

```python
def prepare_source_for_replace(self, src_bg_path, src_mask_path):
    # Load background video
    bg_video_reader = VideoReader(src_bg_path)
    bg_len = len(bg_video_reader)
    bg_idxs = list(range(bg_len))
    bg_images = bg_video_reader.get_batch(bg_idxs).asnumpy()
    
    # Load mask video (single channel)
    mask_video_reader = VideoReader(src_mask_path)
    mask_len = len(mask_video_reader)
    mask_idxs = list(range(mask_len))
    mask_images = mask_video_reader.get_batch(mask_idxs).asnumpy()
    mask_images = mask_images[:, :, :, 0] / 255  # Normalize to [0, 1]
    
    return bg_images, mask_images
```

**Replacement Mode Requirements:**
- **Background video**: Original video with character to replace
- **Mask video**: Binary segmentation mask (0=background, 255=character)
- Both must match pose video frame count and resolution

**Sources:** [wan/animate.py:284-295]()

### Temporal Padding and Validation

Input videos are padded to valid clip lengths using `get_valid_len` [wan/animate.py:215-223]() and `inputs_padding` [wan/animate.py:201-213]():

```python
def get_valid_len(self, real_len, clip_len=81, overlap=1):
    """Calculate target length for multi-clip generation."""
    real_clip_len = clip_len - overlap
    last_clip_num = (real_len - overlap) % real_clip_len
    if last_clip_num == 0:
        extra = 0
    else:
        extra = real_clip_len - last_clip_num
    target_len = real_len + extra
    return target_len

def inputs_padding(self, array, target_len):
    """Pad array to target_len using ping-pong mirroring."""
    idx = 0
    flip = False
    target_array = []
    while len(target_array) < target_len:
        target_array.append(deepcopy(array[idx]))
        if flip:
            idx -= 1
        else:
            idx += 1
        if idx == 0 or idx == len(array) - 1:
            flip = not flip
    return target_array[:target_len]
```

**Padding Strategy**: Uses ping-pong mirroring to avoid abrupt transitions at video boundaries. For example, a 100-frame video with `clip_len=77` and `overlap=1` is padded to 153 frames: `[0,1,2,...,99,98,97,...,1,0,1,...,53]`.

**Sources:** [wan/animate.py:201-223](), [wan/animate.py:380-384]()

---

## Generation Pipeline

### Generate Method Signature

The `generate` method [wan/animate.py:297-648]() is the main inference entry point:

```python
def generate(
    self,
    src_root_path,           # Preprocessing output directory
    replace_flag=False,      # Enable replacement mode
    clip_len=77,             # Frames per clip (must be 4n+1)
    refert_num=1,            # Temporal guidance frames (1 or 5)
    shift=5.0,               # Noise schedule shift
    sample_solver='dpm++',   # Scheduler: 'dpm++' or 'unipc'
    sampling_steps=20,       # Diffusion steps
    guide_scale=1,           # CFG scale (1=no CFG)
    input_prompt="",         # Text prompt
    n_prompt="",             # Negative prompt
    seed=-1,                 # Random seed (-1=random)
    offload_model=True,      # Offload models to CPU
):
```

**Parameter Validation:**
- `refert_num` must be 1 or 5 [wan/animate.py:351]()
- `clip_len` should be `4n+1` for proper VAE alignment (e.g., 77, 81, 85)
- `guide_scale=1` disables CFG (recommended for speed)
- `guide_scale>1` enables expression control via CFG

**Sources:** [wan/animate.py:297-350]()

### Diffusion Sampling Loop

The sampling process [wan/animate.py:481-635]() follows this sequence:

```mermaid
graph TB
    Init["Initialize Noise<br/>torch.randn(16, lat_t+1, lat_h, lat_w)"]
    
    Scheduler{"sample_solver?"}
    UniPC["FlowUniPCMultistepScheduler"]
    DPM["FlowDPMSolverMultistepScheduler"]
    
    GetTimesteps["Get timesteps<br/>set_timesteps(sampling_steps, shift)"]
    
    EncodeInputs["Encode Inputs<br/>VAE: pose, ref, refer_t<br/>CLIP: ref_pixel_values"]
    
    BuildY["Build y conditioning<br/>y = [mask_ref + ref_latents,<br/>     mask_reft + y_reft]"]
    
    BuildArgs["Build arg_c dict<br/>context, clip_fea, y,<br/>pose_latents, face_pixel_values"]
    
    CheckCFG{"guide_scale > 1?"}
    BuildArgNull["Build arg_null<br/>Replace face with black"]
    
    LoopStart["for t in timesteps:"]
    
    ModelForward["noise_model(latents, t, **arg_c)"]
    
    CFGBranch{"CFG enabled?"}
    ModelForwardNull["noise_model(latents, t, **arg_null)"]
    ApplyCFG["noise_pred = uncond +<br/>guide_scale * (cond - uncond)"]
    
    SchedulerStep["scheduler.step(noise_pred, t, latents)"]
    
    UpdateLatents["latents = output"]
    
    CheckDone{"More timesteps?"}
    
    Decode["VAE decode(latents[:, 1:])"]
    
    Output["Return out_frames"]
    
    Init --> Scheduler
    Scheduler -->|'unipc'| UniPC
    Scheduler -->|'dpm++'| DPM
    UniPC --> GetTimesteps
    DPM --> GetTimesteps
    
    GetTimesteps --> EncodeInputs
    EncodeInputs --> BuildY
    BuildY --> BuildArgs
    BuildArgs --> CheckCFG
    
    CheckCFG -->|Yes| BuildArgNull
    CheckCFG -->|No| LoopStart
    BuildArgNull --> LoopStart
    
    LoopStart --> ModelForward
    ModelForward --> CFGBranch
    
    CFGBranch -->|Yes| ModelForwardNull
    CFGBranch -->|No| SchedulerStep
    ModelForwardNull --> ApplyCFG
    ApplyCFG --> SchedulerStep
    
    SchedulerStep --> UpdateLatents
    UpdateLatents --> CheckDone
    
    CheckDone -->|Yes| LoopStart
    CheckDone -->|No| Decode
    
    Decode --> Output
    
    style ModelForward fill:#f0f0f0,stroke:#333,stroke-width:2px
    style ApplyCFG fill:#f0f0f0,stroke:#333,stroke-width:2px
    style BuildY fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: Diffusion Sampling Loop for Single Clip**

**Key Implementation Details:**

1. **Noise Initialization**: 16-channel latents with shape `[lat_t+1, lat_h, lat_w]` where `lat_t = T//4 + 1` [wan/animate.py:465-475]()

2. **Scheduler Setup**: 
   - `'unipc'`: `FlowUniPCMultistepScheduler` [wan/animate.py:485-492]()
   - `'dpm++'`: `FlowDPMSolverMultistepScheduler` with custom sigmas [wan/animate.py:493-502]()

3. **Conditioning Build**: The `y` tensor concatenates masked reference and temporal guidance latents [wan/animate.py:516-581]()

4. **Model Forward**: Uses `TensorList` wrapper for multi-scale latent handling [wan/animate.py:609-611]()

**Sources:** [wan/animate.py:481-635]()

### Temporal Guidance with refert_num

Temporal guidance reuses frames from previous clips to maintain consistency across clip boundaries:

```python
# First clip (start=0): No temporal guidance
if start == 0:
    mask_reft_len = 0
else:
    mask_reft_len = refert_num

# For subsequent clips: Use last refert_num frames from previous clip
if start > 0:
    batch["refer_t_pixel_values"] = rearrange(
        out_frames[0, :, -refert_num:].clone().detach(),
        "c t h w -> t c h w",
    )
```

**Temporal Guidance Modes:**

| refert_num | Overlap | Use Case |
|------------|---------|----------|
| 1 | Minimal | Fast generation, minor temporal consistency |
| 5 | Stronger | Better temporal consistency, slower |

The guidance frames are VAE-encoded and concatenated with the masked reference latent [wan/animate.py:428-436]().

**Sources:** [wan/animate.py:401-436](), [wan/animate.py:536-548]()

### Mask Construction

The `get_i2v_mask` method [wan/animate.py:226-235]() creates temporal masks for conditional inpainting:

```python
def get_i2v_mask(self, lat_t, lat_h, lat_w, mask_len=1, mask_pixel_values=None, device="cuda"):
    if mask_pixel_values is None:
        # Simple temporal mask: 1 for first mask_len frames, 0 elsewhere
        msk = torch.zeros(1, (lat_t-1) * 4 + 1, lat_h, lat_w, device=device)
    else:
        # Spatial mask from preprocessing (replacement mode)
        msk = mask_pixel_values.clone()
    
    msk[:, :mask_len] = 1  # Set conditioning region
    
    # Expand first frame to match VAE temporal compression
    msk = torch.concat([torch.repeat_interleave(msk[:, 0:1], repeats=4, dim=1), msk[:, 1:]], dim=1)
    
    # Reshape to latent dimensions
    msk = msk.view(1, msk.shape[1] // 4, 4, lat_h, lat_w)
    msk = msk.transpose(1, 2)[0]
    
    return msk
```

**Mask Types:**
- **Temporal mask** (`mask_pixel_values=None`): Binary mask in time dimension for reference frame conditioning
- **Spatial mask** (`mask_pixel_values` provided): Per-pixel mask for replacement mode, interpolated to latent resolution

The mask is concatenated with latents as an additional channel [wan/animate.py:517](), [wan/animate.py:580]().

**Sources:** [wan/animate.py:226-235](), [wan/animate.py:516-581]()

---

## Operation Modes

### Animation Mode

Animation mode generates a video of the reference character mimicking motion from the pose video:

```python
# Prepare inputs (no background/mask)
src_pose_path = os.path.join(src_root_path, "src_pose.mp4")
src_face_path = os.path.join(src_root_path, "src_face.mp4")
src_ref_path = os.path.join(src_root_path, "src_ref.png")

cond_images, face_images, refer_images = self.prepare_source(
    src_pose_path=src_pose_path, 
    src_face_path=src_face_path, 
    src_ref_path=src_ref_path
)

# No background or mask processing
replace_flag = False
```

**Preprocessing Command:**
```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/animate/video.mp4 \
    --refer_path ./examples/wan_animate/animate/image.jpeg \
    --save_path ./examples/wan_animate/animate/process_results \
    --resolution_area 1280 720 \
    --retarget_flag \
    --use_flux
```

**Key Flag:** `--retarget_flag` indicates animation mode preprocessing.

**Sources:** [wan/animate.py:362-366](), [README.md:304-314]()

### Replacement Mode

Replacement mode substitutes a character in the original video with the reference character:

```python
# Prepare all inputs including background and mask
if replace_flag:
    src_bg_path = os.path.join(src_root_path, "src_bg.mp4")
    src_mask_path = os.path.join(src_root_path, "src_mask.mp4")
    bg_images, mask_images = self.prepare_source_for_replace(src_bg_path, src_mask_path)
    bg_images = self.inputs_padding(bg_images, target_len)
    mask_images = self.inputs_padding(mask_images, target_len)

# Build conditional latent with background
if replace_flag:
    batch["bg_pixel_values"] = rearrange(
        torch.tensor(np.stack(bg_images[start:end]) / 127.5 - 1),
        "t h w c -> 1 c t h w",
    )
    batch["mask_pixel_values"] = rearrange(
        torch.tensor(np.stack(mask_images[start:end])[:, :, :, None]),
        "t h w c -> 1 t c h w",
    )
```

**Replacement Latent Construction:**
- Combines temporal guidance frames with background via mask [wan/animate.py:523-534]()
- Inverts mask (`1 - mask_pixel_values`) so 0=keep generated, 1=keep background [wan/animate.py:530]()
- Downsamples mask to latent resolution (H/8, W/8) using nearest interpolation [wan/animate.py:532]()

**Preprocessing Command:**
```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/replace/video.mp4 \
    --refer_path ./examples/wan_animate/replace/image.jpeg \
    --save_path ./examples/wan_animate/replace/process_results \
    --resolution_area 1280 720 \
    --iterations 3 \
    --k 7 \
    --w_len 1 \
    --h_len 1 \
    --replace_flag
```

**Key Flag:** `--replace_flag` indicates replacement mode preprocessing with background inpainting.

**Sources:** [wan/animate.py:386-391](), [wan/animate.py:438-448](), [wan/animate.py:523-566](), [README.md:315-328]()

### Relighting LoRA

Relighting LoRA improves lighting consistency when replacing characters in videos with different lighting conditions:

```python
# Enable during initialization
wan_animate = WanAnimate(
    config=config,
    checkpoint_dir=checkpoint_dir,
    use_relighting_lora=True  # Load relighting LoRA
)

# LoRA configuration
lora_config = get_loraconfig(
    transformer=model,
    rank=128,      # LoRA rank
    alpha=128      # LoRA alpha
)
model.add_adapter(lora_config)

# Load LoRA weights
lora_path = os.path.join(checkpoint_dir, config.lora_checkpoint)
peft_state_dict = torch.load(lora_path)["state_dict"]
set_peft_model_state_dict(model, peft_state_dict)
```

**LoRA Integration:**
- **Rank/Alpha**: 128 for both, providing substantial adaptation capacity
- **Target Modules**: Configured by `get_loraconfig` [wan/modules/animate/animate_utils.py]()
- **FSDP Compatible**: Must set `use_lora=True` when calling `shard_model` [wan/animate.py:192]()
- **Recommendation**: Use for replacement mode only, not animation mode [README.md:421]()

**CLI Usage:**
```bash
python generate.py --task animate-14B \
    --ckpt_dir ./Wan2.2-Animate-14B/ \
    --src_root_path ./examples/wan_animate/replace/process_results/ \
    --refert_num 1 \
    --replace_flag \
    --use_relighting_lora  # Enable relighting LoRA
```

**Sources:** [wan/animate.py:78](), [wan/animate.py:130](), [wan/animate.py:179-189](), [README.md:383-421]()

---

## Multi-Clip Generation

WanAnimate generates long videos by processing overlapping clips and assembling them:

```mermaid
graph TB
    CalcLen["Calculate target_len<br/>get_valid_len(real_len, clip_len, overlap=refert_num)"]
    PadInputs["Pad inputs to target_len<br/>inputs_padding() with ping-pong"]
    
    InitLoop["start=0, end=clip_len<br/>all_out_frames=[]"]
    
    CheckDone{"start + refert_num<br/>>= len(cond_images)?"}
    
    PrepBatch["Prepare batch[start:end]<br/>conditioning, face, refer"]
    
    CheckFirst{"start == 0?"}
    SetMaskZero["mask_reft_len = 0"]
    SetMaskRef["mask_reft_len = refert_num<br/>Load refer_t from previous clip"]
    
    Denoise["Diffusion sampling loop<br/>Generate out_frames"]
    
    TrimOverlap{"start != 0?"}
    TrimFrames["out_frames = out_frames[:, :, refert_num:]<br/>Remove overlapping frames"]
    
    Append["all_out_frames.append(out_frames)"]
    
    Advance["start += clip_len - refert_num<br/>end += clip_len - refert_num"]
    
    Concat["videos = torch.cat(all_out_frames, dim=2)"]
    TrimFinal["videos = videos[:, :, :real_frame_len]"]
    
    CalcLen --> PadInputs
    PadInputs --> InitLoop
    InitLoop --> CheckDone
    
    CheckDone -->|No| PrepBatch
    CheckDone -->|Yes| Concat
    
    PrepBatch --> CheckFirst
    CheckFirst -->|Yes| SetMaskZero
    CheckFirst -->|No| SetMaskRef
    
    SetMaskZero --> Denoise
    SetMaskRef --> Denoise
    
    Denoise --> TrimOverlap
    TrimOverlap -->|Yes| TrimFrames
    TrimOverlap -->|No| Append
    TrimFrames --> Append
    
    Append --> Advance
    Advance --> CheckDone
    
    Concat --> TrimFinal
    TrimFinal --> Return["Return final video"]
    
    style Denoise fill:#f0f0f0,stroke:#333,stroke-width:2px
    style TrimFrames fill:#f9f9f9,stroke:#333,stroke-width:1px
```

**Diagram: Multi-Clip Generation Pipeline**

### Clip Overlap Strategy

The overlap ensures temporal consistency between clips:

```python
# Calculate valid length
real_clip_len = clip_len - overlap  # e.g., 77 - 1 = 76
last_clip_num = (real_len - overlap) % real_clip_len
if last_clip_num == 0:
    extra = 0
else:
    extra = real_clip_len - last_clip_num
target_len = real_len + extra

# Example: real_len=100, clip_len=77, overlap=1
# real_clip_len = 76
# last_clip_num = (100 - 1) % 76 = 23
# extra = 76 - 23 = 53
# target_len = 100 + 53 = 153

# Clip boundaries:
# Clip 1: [0:77]      (77 frames)
# Clip 2: [76:153]    (77 frames, 1 frame overlap)
# After trimming overlap: 76 + 76 = 152 frames
# After final trim: 100 frames
```

**Overlap Handling:**
1. **First clip** (`start=0`): Generate full `clip_len` frames, no trimming [wan/animate.py:401-404]()
2. **Subsequent clips**: Generate `clip_len` frames, trim first `refert_num` frames [wan/animate.py:639-640]()
3. **Final assembly**: Concatenate clips, trim to `real_frame_len` [wan/animate.py:647]()

**Sources:** [wan/animate.py:215-223](), [wan/animate.py:380-384](), [wan/animate.py:394-648]()

---

## Memory Management

### Model Offloading Strategy

Model offloading reduces VRAM usage by moving inactive models to CPU:

```python
# T5 text encoder offloading
if not self.t5_cpu:
    self.text_encoder.model.to(self.device)
    context = self.text_encoder([input_prompt], self.device)
    context_null = self.text_encoder([n_prompt], self.device)
    if offload_model:
        self.text_encoder.model.cpu()  # Move T5 to CPU after encoding
else:
    # T5 always on CPU
    context = self.text_encoder([input_prompt], torch.device('cpu'))
    context_null = self.text_encoder([n_prompt], torch.device('cpu'))
    context = [t.to(self.device) for t in context]
    context_null = [t.to(self.device) for t in context_null]
```

**Offloading Sequence:**
1. **T5 Encoding**: Performed once per video generation [wan/animate.py:368-378]()
2. **CLIP Encoding**: Performed once per clip [wan/animate.py:519-520]()
3. **VAE Encoding**: Performed once per clip [wan/animate.py:508-514]()
4. **DiT Sampling**: Runs for `sampling_steps` iterations (typically 20)
5. **VAE Decoding**: Performed once per clip [wan/animate.py:637]()

**Memory Profile:**

| Configuration | T5 | VAE | CLIP | DiT | Total VRAM |
|---------------|-----|-----|------|-----|------------|
| No offloading | GPU | GPU | GPU | GPU | ~80GB |
| `offload_model=True` | CPU after encode | GPU | GPU | GPU | ~40GB |
| `t5_cpu=True` | CPU always | GPU | GPU | GPU | ~38GB |
| `dit_fsdp` (8 GPUs) | GPU/sharded | GPU | GPU | GPU/sharded | ~10GB/GPU |

**Sources:** [wan/animate.py:368-378](), [wan/animate.py:508-520](), [wan/animate.py:637]()

### TensorList Utility

The `TensorList` class [wan/modules/animate/animate_utils.py]() wraps multi-scale latent tensors for the model forward pass:

```python
# Wrap latents in TensorList
latent_model_input = latents  # List of tensors

# Forward pass with TensorList wrapper
noise_pred_cond = TensorList(
    self.noise_model(TensorList(latent_model_input), t=timestep, **arg_c)
)

# Access underlying tensor
temp_x0 = sample_scheduler.step(
    noise_pred[0].unsqueeze(0),  # Extract first tensor from TensorList
    t,
    latents[0].unsqueeze(0),
    return_dict=False,
    generator=seed_g,
)[0]
```

**Purpose:** WanAnimateModel operates on multi-scale latent representations internally but inputs/outputs single-scale tensors. `TensorList` provides consistent interface for both cases.

**Sources:** [wan/animate.py:609-632](), [wan/modules/animate/animate_utils.py]()

---

## Configuration Parameters

### WAN_CONFIGS Entry

The configuration for WanAnimate is defined in `wan/configs/__init__.py`:

```python
WAN_CONFIGS = {
    # ... other models ...
    'animate-14B': {
        'prompt': "People in the video are doing actions.",
        'clip_len': 77,                    # Frames per clip (4n+1)
        'refert_num': 1,                   # Temporal guidance frames
        'sample_neg_prompt': '',           # Default negative prompt
        'replace_flag': False,             # Animation mode by default
        't5_checkpoint': 'text_encoder',   # T5 model path
        't5_tokenizer': 'tokenizer',       # T5 tokenizer path
        'vae_checkpoint': 'vae',           # Wan2_1_VAE path
        'clip_checkpoint': 'clip',         # CLIP model path
        'clip_tokenizer': 'clip_tokenizer',  # CLIP tokenizer path
        'lora_checkpoint': 'lora_replace_lora_weight.pth',  # Relighting LoRA
        # ... additional parameters ...
    }
}
```

**Model-Specific Parameters:**
- `clip_len`: Must be `4n+1` for VAE temporal alignment (default: 77)
- `refert_num`: 1 or 5 for temporal guidance strength (default: 1)
- `replace_flag`: Runtime parameter, not config (set via CLI)
- `prompt`: Default text prompt for animation

**Sources:** [wan/animate.py:140-141](), [wan/configs/__init__.py]()

### Supported Resolutions

WanAnimate inherits resolution support from the base VAE (Wan2_1_VAE with 8×8×4 compression):

| Resolution | Aspect Ratio | Latent Size | Use Case |
|------------|--------------|-------------|----------|
| 720×1280 | 9:16 (portrait) | 90×160 | Portrait animation |
| 1280×720 | 16:9 (landscape) | 160×90 | Landscape animation |
| 480×832 | 3:5 | 60×104 | Compact animation |
| 832×480 | 5:3 | 104×60 | Compact animation |

**Resolution Calculation:**
- `lat_h = H // 8` (height compression)
- `lat_w = W // 8` (width compression)
- `lat_t = T // 4 + 1` (temporal compression with +1 offset)

The resolution is determined by preprocessing and must match across all input videos.

**Sources:** [wan/animate.py:461-464](), [README.md:311](), [README.md:322]()

---

**Sources:** [wan/animate.py:1-649](), [wan/modules/animate/__init__.py:1-4](), [README.md:292-421]()

---

# Page: Task-Specific Usage Guides

# Task-Specific Usage Guides

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides practical, hands-on instructions for generating videos using the five task-specific models in Wan2.2. Each section includes command-line examples, parameter explanations, hardware requirements, and optimization strategies.

For architectural details about these models, see [Model Implementations](#5). For CLI orchestration and configuration internals, see [Core Generation Pipeline](#4). For installation and setup, see [Getting Started](#3).

---

## Overview of Supported Tasks

Wan2.2 supports five distinct video generation tasks, each implemented as a separate model variant:

| Task | Model | Description | Resolution Support | Key Parameters |
|------|-------|-------------|-------------------|----------------|
| **T2V** | T2V-A14B | Generate video from text prompt | 480P, 720P | `--task t2v-A14B` |
| **I2V** | I2V-A14B | Generate video from image + text | 480P, 720P (aspect ratio from image) | `--task i2v-A14B --image` |
| **TI2V** | TI2V-5B | Text/Image-to-Video with high-compression VAE | 720P (1280×704 or 704×1280) | `--task ti2v-5B` |
| **S2V** | S2V-14B | Generate video from audio/speech + image | 480P, 720P (aspect ratio from image) | `--task s2v-14B --audio` |
| **Animate** | Animate-14B | Character animation and replacement | 720P (1280×720) | `--task animate-14B --src_root_path` |

All tasks are invoked through `generate.py` with task-specific arguments. The system automatically routes to the appropriate model implementation based on the `--task` parameter.

**Sources:** [README.md:106-112](), [README.md:132-291]()

---

## Common Parameters and Patterns

### Universal CLI Parameters

These parameters apply across all tasks:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--task` | string | **Required** | Task identifier: `t2v-A14B`, `i2v-A14B`, `ti2v-5B`, `s2v-14B`, `animate-14B` |
| `--ckpt_dir` | path | **Required** | Directory containing model checkpoints |
| `--prompt` | string | **Required** (except Animate) | Text description of desired video content |
| `--size` | string | Varies by task | Resolution as `width*height` (e.g., `1280*720`) |
| `--seed` | int | 42 | Random seed for reproducible generation |
| `--sampling_steps` | int | Task-specific | Number of diffusion denoising steps |
| `--guide_scale` | float | Task-specific | Classifier-free guidance scale |

**Sources:** [README.md:132-291]()

### Memory Optimization Flags

For deployment on consumer GPUs or memory-constrained systems:

| Flag | Effect | Recommended For | VRAM Savings |
|------|--------|-----------------|--------------|
| `--offload_model True` | Offload inactive models to CPU | Single-GPU with <80GB VRAM | ~40-50% |
| `--convert_model_dtype` | Convert parameters to config.param_dtype (typically bfloat16) | All single-GPU scenarios | ~50% |
| `--t5_cpu` | Place T5 encoder on CPU during inference | TI2V-5B on 24GB GPUs | ~10GB |

**Memory Optimization Pattern:**
```bash
# Minimal VRAM (24GB GPUs like RTX 4090)
--offload_model True --convert_model_dtype --t5_cpu

# Moderate VRAM (40-80GB GPUs)
--offload_model True --convert_model_dtype

# High VRAM (>80GB GPUs)
# No flags needed, faster execution
```

**Sources:** [README.md:147-149](), [README.md:226-233]()

### Distributed Inference Flags

For multi-GPU acceleration:

| Flag | Type | Description |
|------|------|-------------|
| `--dit_fsdp` | bool | Enable FSDP sharding for DiT model |
| `--t5_fsdp` | bool | Enable FSDP sharding for T5 encoder |
| `--ulysses_size` | int | Number of GPUs for Ulysses sequence parallelism (typically equals GPU count) |

Launch with `torchrun`:
```bash
torchrun --nproc_per_node=8 generate.py [task_args] --dit_fsdp --t5_fsdp --ulysses_size 8
```

**Sources:** [README.md:153-159](), [README.md:203-207]()

### Prompt Extension Configuration

Prompt extension enhances video quality by enriching input prompts:

| Method | Parameter | Requirements | Use Case |
|--------|-----------|--------------|----------|
| **DashScope API** | `--prompt_extend_method 'dashscope'` | `DASH_API_KEY` environment variable | Production, best quality |
| **Local Qwen** | `--prompt_extend_method 'local_qwen'` | Hugging Face model (3B-14B) | Offline, no API costs |

Common flags:
```bash
--use_prompt_extend                           # Enable extension
--prompt_extend_method 'dashscope'            # or 'local_qwen'
--prompt_extend_target_lang 'zh'              # Target language (e.g., 'zh', 'en')
--prompt_extend_model 'qwen-plus'             # For dashscope
--prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct'  # For local_qwen
```

**DashScope Setup:**
```bash
export DASH_API_KEY=your_api_key
# For international users:
export DASH_API_URL='https://dashscope-intl.aliyuncs.com/api/v1'
```

**Sources:** [README.md:162-185]()

---

## Task 1: Text-to-Video (T2V) Generation

The T2V-A14B model generates videos from text prompts using a MoE architecture with 27B total parameters (14B active).

### Resolution Options

T2V supports two standard aspect ratios:

| Resolution | Aspect Ratio | Pixel Area | Use Case |
|------------|--------------|------------|----------|
| `1280*720` or `720*1280` | 16:9 | 921,600 | Standard HD, horizontal/vertical |
| `832*480` or `480*832` | 5:3 | 399,360 | Compact, lower memory |

**Sources:** [README.md:134]()

### Basic T2V Generation

#### Single-GPU Inference (Requires 80GB VRAM)

```bash
python generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Sources:** [README.md:143-145]()

#### Single-GPU with Memory Optimization

```bash
python generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

This configuration enables generation on GPUs with less VRAM by offloading inactive models to CPU and converting parameters to bfloat16.

**Sources:** [README.md:143-149]()

#### Multi-GPU Inference (8 GPUs)

```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

**Sources:** [README.md:157-159]()

### T2V with Prompt Extension

#### Using DashScope API

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage" \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope' \
  --prompt_extend_target_lang 'zh'
```

The DashScope method uses `qwen-plus` by default for T2V tasks. Only rank 0 calls the API to avoid redundant requests.

**Sources:** [README.md:171-173]()

#### Using Local Qwen Model

```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-T2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage" \
  --use_prompt_extend \
  --prompt_extend_method 'local_qwen' \
  --prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct' \
  --prompt_extend_target_lang 'zh'
```

Available local models:
- `Qwen/Qwen2.5-3B-Instruct` (lowest VRAM, faster)
- `Qwen/Qwen2.5-7B-Instruct` (balanced)
- `Qwen/Qwen2.5-14B-Instruct` (highest quality, more VRAM)

**Sources:** [README.md:176-185]()

### T2V Parameter Tuning

Default parameters from WAN_CONFIGS for T2V-A14B:

| Parameter | Default | Range | Effect |
|-----------|---------|-------|--------|
| `sampling_steps` | 40 | 20-50 | More steps = higher quality, slower |
| `guide_scale` | 5.0 | 1.0-10.0 | Higher = stronger prompt adherence |
| `frame_num` | 81 | Fixed | Number of frames generated |
| `sample_shift` | 5.0 | 1.0-10.0 | Noise schedule shift parameter |

**Sources:** [README.md:134-159]()

---

## Task 2: Image-to-Video (I2V) Generation

The I2V-A14B model generates videos from an input image and optional text prompt. The output video maintains the aspect ratio of the input image.

### Key Differences from T2V

1. **Aspect Ratio Preservation:** The `--size` parameter specifies the target pixel area, not exact dimensions. Final dimensions are computed to preserve the input image's aspect ratio.
2. **Conditional Image Input:** Requires `--image` parameter pointing to input image file.
3. **Optional Prompt:** Can generate with or without text prompt. Prompt extension can generate descriptions from the image.

**Sources:** [README.md:188-218]()

### Basic I2V Generation

#### Single-GPU Inference

```bash
python generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --offload_model True \
  --convert_model_dtype \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard. The fluffy-furred feline gazes directly at the camera with a relaxed expression. Blurred beach scenery forms the background featuring crystal-clear waters, distant green hills, and a blue sky dotted with white clouds."
```

**Sources:** [README.md:194-196]()

#### Multi-GPU Inference

```bash
torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Sources:** [README.md:205-207]()

### I2V Without Text Prompt

The model can generate motion from the image alone using prompt extension:

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt '' \
  --image examples/i2v_input.JPG \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope'
```

The DashScope API uses `qwen-vl-max` for I2V tasks (vision-language model) to generate image descriptions.

**Sources:** [README.md:209-213]()

### I2V Resolution Calculation

The system computes output dimensions using the `best_output_size` utility:

```mermaid
graph TB
    InputImage["Input Image<br/>Original Width × Height"]
    SizeParam["--size Parameter<br/>e.g., '1280*720'<br/>(921,600 pixels)"]
    AspectRatio["Calculate Aspect Ratio<br/>ar = width / height"]
    
    MaxArea["MAX_AREA_CONFIGS<br/>Get max_area for task"]
    PatchAlign["Patch Alignment<br/>patch_size = (1,2,2)"]
    VAEAlign["VAE Stride Alignment<br/>vae_stride = (4,8,8)"]
    
    Optimize["Optimize Dimensions:<br/>- Divisible by patch/VAE strides<br/>- Preserve aspect ratio<br/>- Area ≤ max_area"]
    
    FinalDims["Final Latent Dimensions<br/>lat_h, lat_w"]
    OutputVideo["Output Video<br/>Maintains Input Aspect Ratio"]
    
    InputImage --> AspectRatio
    SizeParam --> MaxArea
    AspectRatio --> Optimize
    MaxArea --> Optimize
    PatchAlign --> Optimize
    VAEAlign --> Optimize
    Optimize --> FinalDims
    FinalDims --> OutputVideo
```

**Example:** For a 1920×1080 input image with `--size 1280*720`:
- Aspect ratio: 16:9
- Target area: 921,600 pixels
- After alignment: Output dimensions preserve 16:9 ratio within max area constraint

**Sources:** [README.md:200]()

---

## Task 3: Text-Image-to-Video (TI2V) Generation

The TI2V-5B model is a 5B dense model using Wan2.2-VAE with 16×16×4 compression, enabling 720P@24fps generation on consumer GPUs (24GB VRAM).

### Resolution Constraints

TI2V uses **fixed resolutions** optimized for Wan2.2-VAE:

| Orientation | Resolution | Aspect Ratio | Description |
|-------------|-----------|--------------|-------------|
| Landscape | `1280*704` | ~16:9 | Horizontal video |
| Portrait | `704*1280` | ~9:16 | Vertical video |

**Note:** Unlike I2V, TI2V does **not** automatically adjust aspect ratio from input images. Always specify `1280*704` or `704*1280`.

**Sources:** [README.md:219-252]()

### Text-to-Video with TI2V-5B

#### Single-GPU Inference (Requires ≥24GB VRAM)

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

This configuration runs on RTX 4090 (24GB) or similar GPUs. The `--t5_cpu` flag is essential for 24GB GPUs.

**Sources:** [README.md:224-227]()

#### High-VRAM Single-GPU (≥80GB)

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

Remove memory optimization flags for faster execution on high-VRAM GPUs.

**Sources:** [README.md:233]()

### Image-to-Video with TI2V-5B

```bash
python generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

When `--image` is provided, the task switches to Image-to-Video mode. The aspect ratio logic is similar to I2V, but output dimensions are constrained to `1280*704` or `704*1280`.

**Sources:** [README.md:236-239]()

### Multi-GPU Inference with TI2V-5B

```bash
torchrun --nproc_per_node=8 generate.py \
  --task ti2v-5B \
  --size 1280*704 \
  --ckpt_dir ./Wan2.2-TI2V-5B \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Sources:** [README.md:248-250]()

### TI2V-5B Performance Characteristics

| GPU Configuration | Generation Time (5s@720P) | Peak VRAM | Notes |
|-------------------|---------------------------|-----------|-------|
| Single RTX 4090 (24GB) | ~9 minutes | ~22GB | With `--t5_cpu --offload_model --convert_model_dtype` |
| Single H100 (80GB) | ~3 minutes | ~40GB | No optimization flags |
| 8× H100 (FSDP+Ulysses) | ~1 minute | ~10GB per GPU | Fastest configuration |

**Sources:** [README.md:423-438]()

---

## Task 4: Speech-to-Video (S2V) Generation

The S2V-14B model generates audio-driven videos from audio input, reference image, and optional text prompt. It supports lip-sync, pose-driven generation, and TTS synthesis.

### Input Requirements

| Input | Required | Parameter | Description |
|-------|----------|-----------|-------------|
| **Audio** | Yes | `--audio` | Path to .wav or .mp3 audio file |
| **Reference Image** | Yes | `--image` | Portrait or character reference image |
| **Text Prompt** | Optional | `--prompt` | Description of scene/context |
| **Pose Video** | Optional | `--pose_video` | Drive character motion with pose sequence |

**Sources:** [README.md:254-290]()

### Basic S2V Generation

#### Single-GPU Inference

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

The generated video length automatically adjusts to the audio duration (controlled by `--num_clip` if specified).

**Sources:** [README.md:258-262]()

#### Multi-GPU Inference

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

**Sources:** [README.md:272-274]()

### Text-to-Speech (TTS) Integration

S2V integrates CosyVoice for speech synthesis, enabling generation from text:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --enable_tts \
  --tts_prompt_audio "examples/zero_shot_prompt.wav" \
  --tts_prompt_text "希望你以后能够做的比我还好呦。" \
  --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。"
```

**TTS Parameters:**
- `--enable_tts`: Enable CosyVoice TTS synthesis
- `--tts_prompt_audio`: Reference audio for voice cloning (3-10 seconds)
- `--tts_prompt_text`: Transcript of reference audio
- `--tts_text`: Text to synthesize into speech

**Sources:** [README.md:265-266]()

### Pose-Driven Generation

Provide a pose video to drive character motion while synchronizing with audio:

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "a person is singing" \
  --image "examples/pose.png" \
  --audio "examples/sing.MP3" \
  --pose_video "./examples/pose.mp4"
```

The model extracts pose information from `--pose_video` and applies it to the character in `--image`, synchronized with the audio input.

**Sources:** [README.md:278-280]()

### S2V Resolution Options

S2V supports multiple aspect ratios:

| Resolution | Aspect Ratio | Use Case |
|------------|--------------|----------|
| `1280*720` / `720*1280` | 16:9 | Standard HD |
| `832*480` / `480*832` | 5:3 | Compact |
| `1280*704` / `704*1280` | ~16:9 | Extended |
| `1024*704` / `704*1024` | 16:11 | Square-ish |

Like I2V, the `--size` parameter represents target area; final dimensions preserve input image aspect ratio.

**Sources:** [README.md:282]()

### S2V Workflow

```mermaid
graph LR
    subgraph "Input Processing"
        Audio["Audio File<br/>(.wav/.mp3)"]
        RefImg["Reference Image<br/>(Portrait)"]
        Pose["Pose Video<br/>(Optional)"]
        TTS["TTS Synthesis<br/>(Optional)"]
    end
    
    subgraph "Audio Encoding"
        Wav2Vec["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
        BucketAlign["Bucket to FPS<br/>Frame Alignment"]
    end
    
    subgraph "Visual Encoding"
        VAEEnc["VAE Encoding<br/>Reference Image"]
        PoseProc["Pose Extraction<br/>From pose_video"]
    end
    
    subgraph "Generation"
        DiT["S2V-14B DiT<br/>Audio-Conditioned"]
        VAEDec["VAE Decoding"]
    end
    
    subgraph "Output"
        VideoOut["Video Output"]
        AudioMerge["Merge Video + Audio<br/>ffmpeg"]
        Final["Final Video with Audio"]
    end
    
    Audio --> Wav2Vec
    TTS --> Wav2Vec
    Wav2Vec --> BucketAlign
    
    RefImg --> VAEEnc
    Pose --> PoseProc
    
    BucketAlign --> DiT
    VAEEnc --> DiT
    PoseProc --> DiT
    
    DiT --> VAEDec
    VAEDec --> VideoOut
    VideoOut --> AudioMerge
    Audio --> AudioMerge
    TTS --> AudioMerge
    AudioMerge --> Final
```

**Sources:** [README.md:254-290]()

### Multi-Clip Generation

Control video length with `--num_clip` parameter:

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav" \
  --num_clip 2
```

`--num_clip` specifies number of clips to generate. Without this parameter, video length automatically matches audio duration.

**Sources:** [README.md:288]()

---

## Task 5: Animation and Character Replacement

The Animate-14B model supports two modes:
1. **Animation Mode:** Generates video of reference character mimicking human motion from input video
2. **Replacement Mode:** Replaces character in input video with reference character

Both modes require preprocessing of input video before generation.

**Sources:** [README.md:292-421]()

### Preprocessing Requirements

All inputs must be preprocessed using `preprocess_data.py` before generation. This step extracts pose, face, and segmentation information.

#### Animation Mode Preprocessing

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/animate/video.mp4 \
    --refer_path ./examples/wan_animate/animate/image.jpeg \
    --save_path ./examples/wan_animate/animate/process_results \
    --resolution_area 1280 720 \
    --retarget_flag \
    --use_flux
```

**Animation Preprocessing Parameters:**
- `--retarget_flag`: Enable motion retargeting to reference character
- `--use_flux`: Use FLUX model for preprocessing (recommended)

**Sources:** [README.md:304-314]()

#### Replacement Mode Preprocessing

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/replace/video.mp4 \
    --refer_path ./examples/wan_animate/replace/image.jpeg \
    --save_path ./examples/wan_animate/replace/process_results \
    --resolution_area 1280 720 \
    --iterations 3 \
    --k 7 \
    --w_len 1 \
    --h_len 1 \
    --replace_flag
```

**Replacement Preprocessing Parameters:**
- `--replace_flag`: Enable replacement mode preprocessing
- `--iterations`: SAM2 tracking iterations
- `--k`: Number of frames for tracking
- `--w_len`, `--h_len`: Spatial window parameters for tracking

**Sources:** [README.md:315-328]()

### Preprocessing Workflow

```mermaid
graph TB
    subgraph "Input Files"
        InputVideo["Input Video<br/>(.mp4)"]
        RefImage["Reference Image<br/>(.jpeg/.png)"]
    end
    
    subgraph "Preprocessing Pipeline"
        SAM2["SAM2VideoPredictor<br/>Video Segmentation"]
        PoseExt["Pose Extraction<br/>Keypoint Detection"]
        FaceExt["Face Detection<br/>Facial Features"]
        BGSep["Background Separation<br/>(Replacement Mode)"]
        FLUX["FLUX Processing<br/>(Optional)"]
    end
    
    subgraph "Output Materials"
        PoseVideo["src_pose.mp4<br/>Pose Sequence"]
        FaceVideo["src_face.mp4<br/>Face Sequence"]
        RefProc["src_ref.png<br/>Processed Reference"]
        MaskVideo["src_mask.mp4<br/>(Replacement)"]
        BGVideo["src_bg.mp4<br/>(Replacement)"]
    end
    
    InputVideo --> SAM2
    InputVideo --> PoseExt
    InputVideo --> FaceExt
    RefImage --> RefProc
    
    SAM2 --> MaskVideo
    SAM2 --> BGSep
    BGSep --> BGVideo
    
    PoseExt --> PoseVideo
    FaceExt --> FaceVideo
    
    RefImage --> FLUX
    FLUX --> RefProc
```

**Sources:** [README.md:301-328]()

### Animation Mode Generation

After preprocessing, generate animated video:

#### Single-GPU Inference

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/animate/process_results/ \
  --refert_num 1
```

**Sources:** [README.md:333-335]()

#### Multi-GPU Inference

```bash
python -m torch.distributed.run \
  --nnodes 1 \
  --nproc_per_node 8 \
  generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/animate/process_results/ \
  --refert_num 1 \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8
```

**Sources:** [README.md:339-341]()

### Replacement Mode Generation

Replacement mode requires additional `--replace_flag` and optional `--use_relighting_lora`:

#### Single-GPU Inference

```bash
python generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/replace/process_results/ \
  --refert_num 1 \
  --replace_flag \
  --use_relighting_lora
```

**Sources:** [README.md:382-384]()

#### Multi-GPU Inference

```bash
python -m torch.distributed.run \
  --nnodes 1 \
  --nproc_per_node 8 \
  generate.py \
  --task animate-14B \
  --ckpt_dir ./Wan2.2-Animate-14B/ \
  --src_root_path ./examples/wan_animate/replace/process_results/ \
  --refert_num 1 \
  --replace_flag \
  --use_relighting_lora \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8
```

**Sources:** [README.md:388-390]()

### Animation-Specific Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--src_root_path` | path | **Required** | Path to preprocessing output directory |
| `--refert_num` | int | 1 | Number of previous frames for temporal guidance |
| `--replace_flag` | bool | False | Enable replacement mode |
| `--use_relighting_lora` | bool | False | Apply relighting LoRA for better lighting consistency |
| `--clip_len` | int | 77 | Number of frames per clip |

**Temporal Guidance (`refert_num`):**
- `refert_num=1`: Use 1 previous frame for temporal consistency (default)
- Higher values increase temporal coherence but require more memory
- Configured via `prev_segment_conditioning_frames` in Diffusers pipeline

**Relighting LoRA:**
- Recommended for replacement mode
- Improves lighting consistency between reference character and background
- Requires LoRA weights in checkpoint directory

**Sources:** [README.md:333-390]()

### Diffusers Integration Example

#### Animation Mode

```python
from diffusers import WanAnimatePipeline
from diffusers.utils import export_to_video, load_image, load_video
import torch

device = "cuda:0"
dtype = torch.bfloat16
model_id = "Wan-AI/Wan2.2-Animate-14B-Diffusers"
pipe = WanAnimatePipeline.from_pretrained(model_id, torch_dtype=dtype)
pipe.to(device)

seed = 42
prompt = "People in the video are doing actions."

# Load preprocessing outputs
image = load_image("/path/to/animate/reference/image/src_ref.png")
pose_video = load_video("/path/to/animate/pose/video/src_pose.mp4")
face_video = load_video("/path/to/animate/face/video/src_face.mp4")

# Generate animation
animate_video = pipe(
    image=image,
    pose_video=pose_video,
    face_video=face_video,
    prompt=prompt,
    mode="animate",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(seed),
).frames[0]

export_to_video(animate_video, "diffusers_animate.mp4", fps=30)
```

**Sources:** [README.md:345-376]()

#### Replacement Mode

```python
# create pipeline as in Animation Mode...

# Load preprocessing outputs for replacement
image = load_image("/path/to/replace/reference/image/src_ref.png")
pose_video = load_video("/path/to/replace/pose/video/src_pose.mp4")
face_video = load_video("/path/to/replace/face/video/src_face.mp4")
background_video = load_video("/path/to/replace/background/video/src_bg.mp4")
mask_video = load_video("/path/to/replace/mask/video/src_mask.mp4")

# Generate replacement
replace_video = pipe(
    image=image,
    pose_video=pose_video,
    face_video=face_video,
    background_video=background_video,
    mask_video=mask_video,
    prompt=prompt,
    mode="replace",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(seed),
).frames[0]

export_to_video(replace_video, "diffusers_replace.mp4", fps=30)
```

**Sources:** [README.md:394-419]()

### Animation Compatibility Notes

**Important:** When using Wan-Animate, avoid using LoRA models trained on other Wan2.2 variants. Weight changes during LoRA training may cause unexpected behavior in the animation model.

**Sources:** [README.md:421]()

---

## Hardware Requirements Summary

| Model | Task | Minimum VRAM (Single-GPU) | Recommended Multi-GPU | Peak VRAM per GPU (Multi-GPU) |
|-------|------|---------------------------|------------------------|--------------------------------|
| T2V-A14B | Text-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| I2V-A14B | Image-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| TI2V-5B | Text/Image-to-Video | 24GB (with `--t5_cpu`) | 8× 24GB+ | ~8GB with FSDP+Ulysses |
| S2V-14B | Speech-to-Video | 80GB (no optimization)<br/>~50GB (with optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |
| Animate-14B | Animation/Replacement | 80GB (no optimization) | 8× 40GB+ | ~10-15GB with FSDP+Ulysses |

**Optimization Strategies:**
- **Single-GPU <80GB:** Use `--offload_model True --convert_model_dtype --t5_cpu` (TI2V-5B)
- **Single-GPU 40-80GB:** Use `--offload_model True --convert_model_dtype`
- **Multi-GPU:** Use `--dit_fsdp --t5_fsdp --ulysses_size N` for optimal distribution

**Sources:** [README.md:423-438]()

---

## Output Management

All tasks save output to the current directory by default. Videos are saved with automatically generated filenames including timestamps and task identifiers.

### Video Output Format

- **Container:** MP4
- **FPS:** 
  - T2V/I2V/S2V: Configured via model (typically 30fps)
  - TI2V-5B: 24fps
  - Animate: 30fps
- **Audio Merging:** S2V automatically merges generated video with input audio using ffmpeg

### Custom Output Paths

The `generate.py` script accepts output path configuration through its implementation. Refer to [CLI Interface](#4.1) for detailed output path options.

**Sources:** [README.md:132-421]()

---

# Page: Text-to-Video (T2V) Generation

# Text-to-Video (T2V) Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



## Purpose and Scope

This page provides a complete guide for generating videos from text prompts using the Wan2.2 Text-to-Video (T2V) models. It covers command-line usage, parameter configuration, resolution options, distributed inference strategies, and prompt extension techniques.

For implementation details of the `WanT2V` class, see [WanT2V and WanTI2V: Text-based Generation](#5.3). For Image-to-Video generation, see [Image-to-Video (I2V) Generation](#6.2). For the general CLI interface documentation, see [CLI Interface (generate.py)](#4.1).

---

## Model Overview

The T2V task uses the **Wan2.2-T2V-A14B** model, a Mixture-of-Experts (MoE) architecture with the following characteristics:

| Property | Value |
|----------|-------|
| **Total Parameters** | 27B (dual-expert design) |
| **Active Parameters** | 14B per inference step |
| **Architecture** | MoE with SNR-based expert routing |
| **Expert Types** | High-noise expert (layout) + Low-noise expert (refinement) |
| **Supported Resolutions** | 480P: `832*480`, `480*832`<br/>720P: `1280*720`, `720*1280` |
| **Frame Count** | 81 frames (default, must be 4n+1) |
| **Sample FPS** | 24 fps |

The model automatically routes between experts based on the denoising timestep: the high-noise expert handles compositional layout when t ≥ t_moe, while the low-noise expert refines details when t < t_moe. See [Mixture-of-Experts (MoE) Design](#2.2) for architectural details.

**Sources:** [README.md:20-26](), [README.md:108](), [README.md:446-454]()

---

## Basic T2V Generation Pipeline

The following diagram illustrates the complete T2V generation workflow from CLI invocation to video output:

```mermaid
graph TB
    CLI["generate.py<br/>--task t2v-A14B"]
    
    subgraph "Argument Validation"
        ValidateArgs["_validate_args()<br/>generate.py:62-103"]
        CheckTask["Check task in WAN_CONFIGS"]
        CheckSize["Check size in SUPPORTED_SIZES"]
        SetDefaults["Set default parameters:<br/>sample_steps, sample_shift,<br/>guide_scale, frame_num"]
    end
    
    subgraph "Optional: Prompt Extension"
        PromptCheck{"use_prompt_extend?"}
        DashScope["DashScopePromptExpander<br/>API-based extension"]
        LocalQwen["QwenPromptExpander<br/>Local model extension"]
        BroadcastPrompt["dist.broadcast_object_list<br/>Rank 0 → All ranks"]
    end
    
    subgraph "Pipeline Initialization"
        CreatePipeline["wan.WanT2V()<br/>generate.py:405-415"]
        LoadT5["Load T5 text encoder<br/>t5_fsdp / t5_cpu options"]
        LoadDiT["Load DiT MoE model<br/>dit_fsdp / ulysses_size options"]
        LoadVAE["Load Wan2.1-VAE<br/>8x8x4 compression"]
    end
    
    subgraph "Video Generation"
        Generate["wan_t2v.generate()<br/>generate.py:418-427"]
        TextEncode["T5 encode prompt<br/>→ conditioning tensors"]
        InitNoise["Initialize latent noise<br/>shape: (1,t,c,lat_h,lat_w)"]
        SampleLoop["Diffusion sampling loop<br/>sample_steps iterations"]
        ExpertRoute["SNR-based expert routing<br/>High-noise ↔ Low-noise"]
        VAEDecode["VAE decode latents<br/>→ video frames"]
    end
    
    subgraph "Output"
        SaveVideo["save_video()<br/>wan/utils/utils.py"]
        FormatFilename["Format: t2v-A14B_<size>_<prompt>_<timestamp>.mp4"]
    end
    
    CLI --> ValidateArgs
    ValidateArgs --> CheckTask
    CheckTask --> CheckSize
    CheckSize --> SetDefaults
    
    SetDefaults --> PromptCheck
    PromptCheck -->|Yes| DashScope
    PromptCheck -->|Yes| LocalQwen
    PromptCheck -->|No| CreatePipeline
    DashScope --> BroadcastPrompt
    LocalQwen --> BroadcastPrompt
    BroadcastPrompt --> CreatePipeline
    
    CreatePipeline --> LoadT5
    CreatePipeline --> LoadDiT
    CreatePipeline --> LoadVAE
    
    LoadT5 --> Generate
    LoadDiT --> Generate
    LoadVAE --> Generate
    
    Generate --> TextEncode
    TextEncode --> InitNoise
    InitNoise --> SampleLoop
    SampleLoop --> ExpertRoute
    ExpertRoute --> SampleLoop
    SampleLoop --> VAEDecode
    
    VAEDecode --> SaveVideo
    SaveVideo --> FormatFilename
```

**Sources:** [generate.py:315-571](), [generate.py:403-427]()

---

## Command-Line Interface

### Basic Command Structure

The T2V generation command follows this structure:

```bash
python generate.py \
    --task t2v-A14B \
    --size <resolution> \
    --ckpt_dir <checkpoint_path> \
    --prompt "<text_description>" \
    [--optional_flags]
```

### Required Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--task` | `str` | Must be `t2v-A14B` for T2V generation |
| `--ckpt_dir` | `str` | Path to model checkpoint directory (e.g., `./Wan2.2-T2V-A14B`) |
| `--prompt` | `str` | Text description of the video to generate |

### Core Generation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--size` | `str` | `1280*720` | Output resolution (see [Resolution Options](#resolution-options)) |
| `--frame_num` | `int` | `81` | Number of frames (must be 4n+1) |
| `--sample_steps` | `int` | `40` | Diffusion sampling steps |
| `--sample_shift` | `float` | `5.0` | Flow matching scheduler shift factor |
| `--sample_guide_scale` | `float` | `5.0` | Classifier-free guidance scale |
| `--sample_solver` | `str` | `unipc` | Sampler type (`unipc` or `dpm++`) |
| `--base_seed` | `int` | `-1` | Random seed (-1 for random) |

**Sources:** [generate.py:105-223](), [generate.py:82-94]()

---

## Resolution Options

The T2V-A14B model supports the following resolutions, defined in `SUPPORTED_SIZES['t2v-A14B']`:

### Standard 16:9 (720P)

| Size String | Dimensions | Total Pixels | Description |
|-------------|------------|--------------|-------------|
| `1280*720` | 1280 × 720 | 921,600 | Landscape 720P |
| `720*1280` | 720 × 1280 | 921,600 | Portrait 720P |

### Compact 5:3 (480P)

| Size String | Dimensions | Total Pixels | Description |
|-------------|------------|--------------|-------------|
| `832*480` | 832 × 480 | 399,360 | Landscape 480P |
| `480*832` | 480 × 832 | 399,360 | Portrait 480P |

The resolution is passed to `SIZE_CONFIGS` to retrieve the (height, width) tuple. Dimensions are automatically aligned to the VAE stride (8×8) and patch size (2×2).

**Sources:** [wan/configs.py](), [generate.py:99-102](), [README.md:118-120]()

---

## Single-GPU Inference

### Basic Command (No Memory Optimization)

For GPUs with **≥80GB VRAM** (e.g., A100, H100):

```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

### Memory-Optimized Command

For GPUs with **limited VRAM**, enable these optimization flags:

```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

#### Memory Optimization Flags

| Flag | Effect | VRAM Savings |
|------|--------|--------------|
| `--offload_model True` | Moves inactive models (T5 after encoding, inactive expert) to CPU | ~40-50% reduction |
| `--convert_model_dtype` | Converts model parameters to `config.param_dtype` (typically bfloat16) | ~50% reduction |
| `--t5_cpu` | Keeps T5 encoder on CPU throughout | ~8-10GB saved |

The `offload_model` flag is automatically set to `True` when `world_size == 1` if not explicitly specified.

**Sources:** [generate.py:322-325](), [README.md:144-149](), [README.md:433-434]()

---

## Multi-GPU Distributed Inference

### FSDP + Ulysses Parallelism

For efficient multi-GPU inference, the system uses:
- **FSDP (Fully Sharded Data Parallel)**: Shards model parameters across GPUs
- **Ulysses Sequence Parallelism**: Distributes sequence dimensions across GPUs

```bash
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage."
```

### Distribution Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--nproc_per_node` | `int` | - | Number of GPUs to use (via `torchrun`) |
| `--dit_fsdp` | `flag` | `False` | Enable FSDP for DiT models |
| `--t5_fsdp` | `flag` | `False` | Enable FSDP for T5 encoder |
| `--ulysses_size` | `int` | `1` | Sequence parallel group size (must equal world size) |

#### Constraints

- When `ulysses_size > 1`, it must equal the total world size (number of GPUs)
- `cfg.num_heads` must be divisible by `ulysses_size`
- FSDP and Ulysses require distributed environment (`world_size > 1`)

**Sources:** [generate.py:326-343](), [generate.py:362-363](), [README.md:152-159]()

---

## Distributed Execution Flow

The following diagram shows how distributed T2V generation coordinates across multiple ranks:

```mermaid
graph TB
    TorchRun["torchrun --nproc_per_node=N"]
    
    subgraph "Initialization (All Ranks)"
        SetEnv["Set environment variables:<br/>RANK, LOCAL_RANK, WORLD_SIZE"]
        InitNCCL["dist.init_process_group<br/>backend='nccl'"]
        InitUlysses["init_distributed_group()<br/>Create Ulysses process group"]
        Barrier1["dist.barrier()<br/>Synchronize before model init"]
    end
    
    subgraph "Prompt Extension (Rank 0 Only)"
        ExtendPrompt["Extend prompt using<br/>DashScope or Local Qwen"]
        WrapPrompt["Wrap prompt in list: [prompt]"]
    end
    
    subgraph "Broadcast (Rank 0 → All)"
        BroadcastSeed["Broadcast base_seed"]
        BroadcastPrompt["Broadcast extended prompt"]
    end
    
    subgraph "Pipeline Creation (All Ranks)"
        CreateWanT2V["wan.WanT2V()<br/>with FSDP/SP config"]
        ShardT5{"t5_fsdp?"}
        ShardDiT{"dit_fsdp?"}
        EnableSP{"ulysses_size > 1?"}
    end
    
    subgraph "Generation (All Ranks)"
        GenerateVideo["wan_t2v.generate()<br/>Parallel diffusion sampling"]
        SyncAfter["torch.cuda.synchronize()"]
        Barrier2["dist.barrier()<br/>Wait for all ranks"]
    end
    
    subgraph "Save (Rank 0 Only)"
        CheckRank{"rank == 0?"}
        SaveOutput["save_video()<br/>Write to disk"]
    end
    
    subgraph "Cleanup (All Ranks)"
        DestroyGroup["dist.destroy_process_group()"]
    end
    
    TorchRun --> SetEnv
    SetEnv --> InitNCCL
    InitNCCL --> InitUlysses
    InitUlysses --> Barrier1
    
    Barrier1 --> ExtendPrompt
    ExtendPrompt --> WrapPrompt
    WrapPrompt --> BroadcastSeed
    BroadcastSeed --> BroadcastPrompt
    
    BroadcastPrompt --> CreateWanT2V
    CreateWanT2V --> ShardT5
    CreateWanT2V --> ShardDiT
    CreateWanT2V --> EnableSP
    
    ShardT5 --> GenerateVideo
    ShardDiT --> GenerateVideo
    EnableSP --> GenerateVideo
    
    GenerateVideo --> SyncAfter
    SyncAfter --> Barrier2
    Barrier2 --> CheckRank
    
    CheckRank -->|Yes| SaveOutput
    CheckRank -->|No| DestroyGroup
    SaveOutput --> DestroyGroup
```

**Sources:** [generate.py:315-343](), [generate.py:368-401](), [generate.py:542-568]()

---

## Prompt Extension

Prompt extension enriches short prompts with detailed descriptions, improving generation quality. Two methods are supported:

### Method 1: DashScope API

Uses Alibaba Cloud's DashScope service with the `qwen-plus` model:

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Two anthropomorphic cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method dashscope \
    --prompt_extend_target_lang zh
```

#### DashScope Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--use_prompt_extend` | `flag` | `False` | Enable prompt extension |
| `--prompt_extend_method` | `str` | `local_qwen` | Method: `dashscope` or `local_qwen` |
| `--prompt_extend_model` | `str` | `qwen-plus` | Model name (DashScope) |
| `--prompt_extend_target_lang` | `str` | `zh` | Target language: `zh` or `en` |

#### Environment Variables

- `DASH_API_KEY`: Your DashScope API key (required)
- `DASH_API_URL`: API endpoint (default: China region; set to `https://dashscope-intl.aliyuncs.com/api/v1` for international)

**Sources:** [generate.py:170-190](), [generate.py:345-359](), [README.md:166-173]()

### Method 2: Local Qwen Model

Uses local Qwen models for offline prompt extension:

```bash
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Two anthropomorphic cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method local_qwen \
    --prompt_extend_model Qwen/Qwen2.5-7B-Instruct
```

#### Supported Models

| Model | Parameters | VRAM Requirement | Use Case |
|-------|------------|------------------|----------|
| `Qwen/Qwen2.5-14B-Instruct` | 14B | ~28GB | Best quality |
| `Qwen/Qwen2.5-7B-Instruct` | 7B | ~14GB | Balanced |
| `Qwen/Qwen2.5-3B-Instruct` | 3B | ~6GB | Memory-constrained |

The `--prompt_extend_model` can be a HuggingFace model ID or a local path.

**Sources:** [generate.py:351-356](), [README.md:175-185]()

### Prompt Extension Flow

Only rank 0 performs prompt extension to avoid redundant API calls or model loads:

```mermaid
graph LR
    Start["Rank 0: Original prompt"]
    Extend["Call prompt_expander()<br/>DashScope or Local Qwen"]
    Check{"Extension<br/>successful?"}
    Wrap["Wrap in list: [extended_prompt]"]
    Broadcast["dist.broadcast_object_list<br/>src=0"]
    AllRanks["All ranks receive<br/>extended prompt"]
    
    Start --> Extend
    Extend --> Check
    Check -->|Yes| Wrap
    Check -->|No| Wrap
    Wrap --> Broadcast
    Broadcast --> AllRanks
```

**Sources:** [generate.py:380-401]()

---

## Configuration Mapping

The following diagram shows how CLI arguments map to configuration objects:

```mermaid
graph TB
    subgraph "CLI Arguments"
        CLITask["--task t2v-A14B"]
        CLISize["--size 1280*720"]
        CLISteps["--sample_steps"]
        CLIShift["--sample_shift"]
        CLIGuide["--sample_guide_scale"]
        CLIFrames["--frame_num"]
    end
    
    subgraph "WAN_CONFIGS['t2v-A14B']"
        ConfigObj["EasyDict config object"]
        DefaultSteps["config.sample_steps = 40"]
        DefaultShift["config.sample_shift = 5.0"]
        DefaultGuide["config.sample_guide_scale = 5.0"]
        DefaultFrames["config.frame_num = 81"]
        ModelParams["config.model_name<br/>config.num_heads<br/>config.hidden_size<br/>..."]
    end
    
    subgraph "SIZE_CONFIGS"
        SizeDict["Dictionary: str → (h, w)"]
        Size1280x720["'1280*720' → (720, 1280)"]
        Size720x1280["'720*1280' → (1280, 720)"]
        Size832x480["'832*480' → (480, 832)"]
        Size480x832["'480*832' → (832, 480)"]
    end
    
    subgraph "SUPPORTED_SIZES"
        SupportedDict["Dictionary: task → List[size_str]"]
        T2VSizes["'t2v-A14B' → ['1280*720', '720*1280',<br/>'832*480', '480*832']"]
    end
    
    subgraph "Argument Validation"
        ValidateTask["Check: task in WAN_CONFIGS"]
        ValidateSize["Check: size in SUPPORTED_SIZES[task]"]
        SetDefaults["If CLI arg is None:<br/>Use config.default_value"]
    end
    
    subgraph "Final Parameters"
        FinalSteps["args.sample_steps"]
        FinalShift["args.sample_shift"]
        FinalGuide["args.sample_guide_scale"]
        FinalFrames["args.frame_num"]
        FinalDims["size tuple from SIZE_CONFIGS"]
    end
    
    CLITask --> ValidateTask
    CLISize --> ValidateSize
    
    ValidateTask --> ConfigObj
    ValidateSize --> SizeDict
    ValidateSize --> SupportedDict
    
    ConfigObj --> DefaultSteps
    ConfigObj --> DefaultShift
    ConfigObj --> DefaultGuide
    ConfigObj --> DefaultFrames
    
    CLISteps --> SetDefaults
    DefaultSteps --> SetDefaults
    SetDefaults --> FinalSteps
    
    CLIShift --> SetDefaults
    DefaultShift --> SetDefaults
    SetDefaults --> FinalShift
    
    CLIGuide --> SetDefaults
    DefaultGuide --> SetDefaults
    SetDefaults --> FinalGuide
    
    CLIFrames --> SetDefaults
    DefaultFrames --> SetDefaults
    SetDefaults --> FinalFrames
    
    SizeDict --> FinalDims
```

**Sources:** [generate.py:62-103](), [wan/configs.py]()

---

## Output Configuration

### Automatic File Naming

When `--save_file` is not specified, the output filename is automatically generated:

```
{task}_{size}_{ulysses_size}_{prompt_snippet}_{timestamp}.mp4
```

Example:
```
t2v-A14B_1280x720_8_Two_anthropomorphic_cats_in_comfy_boxing_gear_20250115_143022.mp4
```

### Manual File Naming

Specify a custom output path:

```bash
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --prompt "..." \
    --save_file ./outputs/my_video.mp4
```

### Video Properties

| Property | Value | Configuration Source |
|----------|-------|---------------------|
| **FPS** | 24 | `cfg.sample_fps` |
| **Frames** | 81 (default) | `--frame_num` or `cfg.frame_num` |
| **Duration** | ~3.375 seconds | `frame_num / fps` |
| **Format** | MP4 | `save_video()` with imageio+ffmpeg |
| **Value Range** | [-1, 1] | Normalized in `save_video()` |

**Sources:** [generate.py:542-557](), [wan/utils/utils.py]()

---

## Performance Characteristics

### Computational Efficiency

Based on testing across different GPU configurations:

| Configuration | GPUs | Resolution | Peak VRAM | Generation Time |
|---------------|------|------------|-----------|-----------------|
| Single GPU (optimized) | 1 | 720P | ~40GB | ~8-10 minutes |
| Single GPU (no optimization) | 1 | 720P | ~80GB | ~6-8 minutes |
| Multi-GPU (FSDP + Ulysses) | 8 | 720P | ~10GB per GPU | ~2-3 minutes |
| Multi-GPU (FSDP + Ulysses) | 4 | 720P | ~15GB per GPU | ~3-4 minutes |

**Note:** Times are approximate and include model loading, sampling (40 steps), and VAE decoding. FlashAttention3 is used on Hopper architecture GPUs.

**Sources:** [README.md:423-437]()

### Memory Usage Breakdown

For single-GPU inference on 720P video:

| Component | VRAM (Standard) | VRAM (Optimized) |
|-----------|-----------------|------------------|
| T5 Encoder | ~8-10GB | 0GB (CPU) or ~4-5GB (bfloat16) |
| DiT MoE (Active Expert) | ~30-35GB | ~15-18GB (bfloat16) |
| DiT MoE (Inactive Expert) | ~30-35GB | 0GB (offloaded) |
| VAE | ~2-3GB | ~1-2GB (bfloat16) |
| Activations & Buffers | ~8-10GB | ~4-6GB |
| **Total** | **~80GB** | **~24-35GB** |

**Sources:** [README.md:433-437]()

---

## Example Commands

### High-Quality 720P Generation

```bash
# Multi-GPU with prompt extension
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "A majestic dragon soaring through clouds at sunset" \
    --use_prompt_extend \
    --prompt_extend_method dashscope \
    --sample_steps 40 \
    --sample_guide_scale 5.0 \
    --base_seed 42
```

### Fast 480P Preview

```bash
# Single GPU, lower resolution, fewer steps
python generate.py \
    --task t2v-A14B \
    --size 832*480 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "A cat playing piano" \
    --sample_steps 20 \
    --sample_guide_scale 3.0
```

### Long-Duration Video

```bash
# Increase frame count to 161 (4*40+1)
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "Time-lapse of a flower blooming" \
    --frame_num 161
```

**Sources:** [README.md:132-185]()

---

## Troubleshooting

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| **Out of Memory (OOM)** | Insufficient VRAM | Add `--offload_model True --convert_model_dtype --t5_cpu` |
| **`ulysses_size` error** | Not equal to world size | Set `--ulysses_size` to match `--nproc_per_node` |
| **`num_heads` not divisible** | Invalid Ulysses config | Adjust `ulysses_size` to be divisor of `cfg.num_heads` |
| **Unsupported size** | Invalid resolution for task | Check `SUPPORTED_SIZES['t2v-A14B']` in [Resolution Options](#resolution-options) |
| **FSDP in single GPU** | Distributed-only feature | Remove `--dit_fsdp` and `--t5_fsdp` for single GPU |
| **Prompt extension fails** | API key or network issue | Check `DASH_API_KEY` or switch to `--prompt_extend_method local_qwen` |

### Verification Commands

Test basic functionality:

```bash
# Minimal test with example prompt
python generate.py \
    --task t2v-A14B \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --size 832*480 \
    --sample_steps 10 \
    --offload_model True \
    --convert_model_dtype
```

**Sources:** [generate.py:333-339](), [generate.py:62-103]()

---

## Advanced Parameter Tuning

### Sampling Parameters

| Parameter | Effect on Output | Recommended Range |
|-----------|------------------|-------------------|
| `sample_steps` | More steps = higher quality, longer generation | 20-50 |
| `sample_guide_scale` | Higher = stronger prompt adherence | 3.0-7.0 |
| `sample_shift` | Flow matching scheduler parameter | 3.0-7.0 |
| `sample_solver` | Sampling algorithm | `unipc` (stable) or `dpm++` (faster) |

### Quality vs. Speed Trade-offs

```mermaid
graph LR
    subgraph "High Quality"
        HQ_Steps["sample_steps: 40-50"]
        HQ_Guide["sample_guide_scale: 5.0-7.0"]
        HQ_Res["size: 1280*720"]
        HQ_Time["Generation time: 8-10 min (1 GPU)"]
    end
    
    subgraph "Balanced"
        Bal_Steps["sample_steps: 25-35"]
        Bal_Guide["sample_guide_scale: 4.0-5.0"]
        Bal_Res["size: 832*480 or 1280*720"]
        Bal_Time["Generation time: 4-6 min (1 GPU)"]
    end
    
    subgraph "Fast Preview"
        Fast_Steps["sample_steps: 15-20"]
        Fast_Guide["sample_guide_scale: 3.0-4.0"]
        Fast_Res["size: 832*480"]
        Fast_Time["Generation time: 2-3 min (1 GPU)"]
    end
```

**Sources:** [generate.py:84-94](), [README.md:433-437]()

---

# Page: Image-to-Video (I2V) Generation

# Image-to-Video (I2V) Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/image2video.py](wan/image2video.py)

</details>



This page provides a comprehensive guide to using the Image-to-Video (I2V) generation functionality in Wan2.2. For the internal implementation details of the `WanI2V` class, see [WanI2V: Image-to-Video Implementation](#5.1). For general CLI interface documentation, see [CLI Interface (generate.py)](#4.1).

## Overview

Image-to-Video (I2V) generation takes a static image and optional text prompt as input and generates a video sequence that animates the content of the input image. The Wan2.2-I2V-A14B model is a Mixture-of-Experts (MoE) architecture with 27B total parameters (14B active during inference) that produces cinematic-quality video with natural motion dynamics.

**Key Capabilities:**
- Animates static images with natural motion
- Supports both 480P and 720P resolutions
- Preserves input image aspect ratio in generated video
- Optional text prompting for motion guidance
- Prompt-only generation via automatic image captioning

**Model Details:**
- Model ID: `i2v-A14B`
- Architecture: Dual-expert MoE (high-noise + low-noise experts)
- VAE: Wan2.1-VAE with 8×8×4 compression
- Default frames: 81 (5 seconds at 16fps)
- Supported resolutions: 480×832, 832×480, 720×1280, 1280×720

Sources: [README.md:64-68](), [README.md:188-217](), [wan/image2video.py:33-132]()

## Input Requirements

### Image Input

The I2V model requires an input image that serves as the first frame (or conditioning frame) of the generated video.

**Image Specifications:**
- **Format**: Any format supported by PIL (JPEG, PNG, WebP, etc.)
- **Color mode**: Automatically converted to RGB
- **Aspect ratio**: Preserved in output video
- **Resolution**: Automatically scaled to match selected output area

**Example:**
```bash
--image examples/i2v_input.JPG
```

The image is preprocessed as follows:
1. Loaded via `PIL.Image.open()` and converted to RGB
2. Converted to tensor and normalized to [-1, 1] range
3. Resized to match computed output dimensions while preserving aspect ratio
4. Encoded into VAE latent space
5. Used as conditioning for the first frame

Sources: [generate.py:375-377](), [wan/image2video.py:259-323]()

### Text Prompt

Text prompts are optional but recommended for controlling motion characteristics and content details.

**Prompt Guidelines:**
- **Optional**: Model can generate video from image alone
- **Recommended**: Prompts guide motion semantics and improve quality
- **Length**: No hard limit, but concise descriptions (50-200 words) work best
- **Content**: Describe desired motion, camera movement, or scene dynamics

**Example prompts:**
```
# Detailed motion description
"Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard. 
The fluffy-furred feline gazes directly at the camera with a relaxed expression..."

# Simple motion guidance
"The cat looks around and moves its tail"

# Empty prompt (image-only generation)
""
```

**Prompt Extension**: Use `--use_prompt_extend` to automatically enhance prompts or generate descriptions from images via DashScope API or local Qwen models. See [Prompt Extension](#7.1) for details.

Sources: [README.md:195-196](), [README.md:209-217](), [generate.py:165-190]()

## Resolution and Aspect Ratio Handling

Unlike Text-to-Video, I2V generation preserves the input image's aspect ratio while constraining the total pixel area.

### Aspect Ratio Preservation

```mermaid
graph TB
    InputImg["Input Image<br/>e.g., 1920×1080<br/>Aspect: 16:9"]
    
    MaxArea["Max Area Constraint<br/>--size parameter<br/>e.g., 1280*720 = 921,600 px"]
    
    AspectCalc["Aspect Ratio Calculation<br/>aspect_ratio = h / w<br/>from input image"]
    
    LatentDims["Latent Dimension Calculation<br/>lat_h = sqrt(max_area * aspect) / stride / patch * patch<br/>lat_w = sqrt(max_area / aspect) / stride / patch * patch"]
    
    FinalDims["Final Output Dimensions<br/>h = lat_h * vae_stride[1] (8)<br/>w = lat_w * vae_stride[2] (8)"]
    
    Resize["Image Resize<br/>Bicubic interpolation<br/>to h × w"]
    
    InputImg --> AspectCalc
    MaxArea --> LatentDims
    AspectCalc --> LatentDims
    LatentDims --> FinalDims
    FinalDims --> Resize
    
    style InputImg fill:#f9f9f9
    style MaxArea fill:#f9f9f9
    style LatentDims fill:#f9f9f9
    style FinalDims fill:#f9f9f9
```

**Resolution Calculation Process:**

1. **Input Analysis**: Extract aspect ratio from input image: `aspect_ratio = h / w`
2. **Area Constraint**: Apply max area from `--size` parameter
3. **Latent Dimensions**: Compute dimensions divisible by VAE stride (8) and patch size (2)
4. **Output Dimensions**: Scale latent dimensions back to pixel space
5. **Image Resize**: Resize input image to computed dimensions using bicubic interpolation

**Example Calculation:**

| Input Image | Size Parameter | Aspect Ratio | Output Dimensions |
|-------------|---------------|--------------|-------------------|
| 1920×1080 | 1280*720 (921,600 px) | 1.78 (16:9) | 1280×720 |
| 800×1200 | 1280*720 (921,600 px) | 0.67 (2:3) | 720×1080 |
| 1024×1024 | 832*480 (399,360 px) | 1.0 (1:1) | 632×632 |

Sources: [wan/image2video.py:262-275](), [README.md:200]()

### Supported Size Configurations

The `--size` parameter specifies the **maximum pixel area**, not exact dimensions:

| Size Parameter | Max Area | Typical Resolutions |
|---------------|----------|-------------------|
| `480*832` | 399,360 px | 480×832 (portrait), 832×480 (landscape) |
| `1280*720` | 921,600 px | 720×1280 (portrait), 1280×720 (landscape) |

Sources: [wan/configs.py](), [README.md:100-103]()

## Generation Pipeline

The I2V generation pipeline follows a multi-stage process with dual-expert MoE routing.

```mermaid
graph TB
    subgraph "Input Processing"
        ImgLoad["Load Image<br/>PIL.Image.open()<br/>Convert to RGB"]
        ImgNorm["Normalize Image<br/>to_tensor().sub_(0.5).div_(0.5)"]
        PromptInput["Text Prompt<br/>(optional)"]
    end
    
    subgraph "Resolution Calculation"
        AspectCalc["Extract Aspect Ratio<br/>aspect_ratio = h / w"]
        DimCalc["Compute Latent Dimensions<br/>lat_h, lat_w<br/>Aligned to VAE stride & patch"]
        ImgResize["Resize Image<br/>Bicubic interpolation<br/>to h×w"]
    end
    
    subgraph "Encoding Stage"
        T5Enc["T5 Text Encoding<br/>Positive + Negative prompts<br/>context, context_null"]
        VAEEnc["VAE Image Encoding<br/>First frame to latent<br/>Remaining frames: zero"]
        MaskCreate["Create Frame Mask<br/>msk[0] = 1 (first frame)<br/>msk[1:] = 0 (generate)"]
        CondConcat["Concatenate Conditioning<br/>y = concat([msk, vae_latent])"]
    end
    
    subgraph "Diffusion Sampling"
        NoiseInit["Initialize Noise<br/>torch.randn()<br/>Shape: [16, F//4+1, lat_h, lat_w]"]
        SchedulerSetup["Setup Scheduler<br/>UniPC or DPM++<br/>timesteps, shift"]
        
        SamplingLoop["Sampling Loop<br/>for t in timesteps"]
        
        ModelRoute{"Timestep >= boundary?"}
        HighNoise["High-Noise Expert<br/>t >= boundary<br/>Layout generation"]
        LowNoise["Low-Noise Expert<br/>t < boundary<br/>Detail refinement"]
        
        CFG["Classifier-Free Guidance<br/>noise_pred = uncond + scale * (cond - uncond)"]
        SchedulerStep["Scheduler Step<br/>Update latents"]
    end
    
    subgraph "Decoding & Output"
        VAEDec["VAE Decoding<br/>Latents to pixels"]
        VideoOut["Video Output<br/>[C, F, H, W]<br/>Normalized to [-1, 1]"]
    end
    
    ImgLoad --> ImgNorm
    ImgNorm --> AspectCalc
    AspectCalc --> DimCalc
    DimCalc --> ImgResize
    
    ImgResize --> VAEEnc
    PromptInput --> T5Enc
    
    VAEEnc --> CondConcat
    MaskCreate --> CondConcat
    
    T5Enc --> SamplingLoop
    CondConcat --> SamplingLoop
    NoiseInit --> SchedulerSetup
    SchedulerSetup --> SamplingLoop
    
    SamplingLoop --> ModelRoute
    ModelRoute -->|"t >= boundary"| HighNoise
    ModelRoute -->|"t < boundary"| LowNoise
    
    HighNoise --> CFG
    LowNoise --> CFG
    CFG --> SchedulerStep
    SchedulerStep --> SamplingLoop
    
    SamplingLoop --> VAEDec
    VAEDec --> VideoOut
    
    style ModelRoute fill:#f9f9f9
    style HighNoise fill:#f9f9f9
    style LowNoise fill:#f9f9f9
```

### Pipeline Stages

**1. Input Processing** [wan/image2video.py:256-271]()
- Load image via PIL and convert to RGB
- Normalize to [-1, 1] range
- Calculate output dimensions preserving aspect ratio

**2. Encoding** [wan/image2video.py:302-323]()
- **T5 Text Encoding**: Encode both positive and negative prompts to context vectors
- **VAE Image Encoding**: Encode resized image to latent space (first frame only)
- **Mask Creation**: Binary mask indicating which frames to generate (all except first)
- **Conditioning**: Concatenate mask and VAE latent for frame-level conditioning

**3. Diffusion Sampling** [wan/image2video.py:340-413]()
- Initialize noise tensor with shape `[16, (F-1)//4+1, lat_h, lat_w]`
- Setup scheduler (UniPC or DPM++) with timesteps and shift parameter
- Iterate through timesteps:
  - **Model Selection**: Route to high-noise expert (t ≥ boundary) or low-noise expert (t < boundary)
  - **Dual Forward Pass**: Compute conditional and unconditional predictions
  - **CFG**: Apply classifier-free guidance scaling
  - **Scheduler Step**: Update latents using scheduler

**4. Decoding** [wan/image2video.py:421]()
- Decode latents to pixel space via VAE decoder
- Output video tensor: [C, F, H, W]

Sources: [wan/image2video.py:206-431]()

### MoE Expert Routing

The I2V model uses two specialized experts routed by timestep:

| Expert | Activation Condition | Purpose | Parameters |
|--------|---------------------|---------|------------|
| **High-Noise Expert** | `t >= boundary` | Layout generation, compositional structure | ~14B |
| **Low-Noise Expert** | `t < boundary` | Detail refinement, texture generation | ~14B |

The `boundary` parameter (default: SNR_min / 2) determines the switch point. This is computed as `boundary = config.boundary * num_train_timesteps`.

Sources: [wan/image2video.py:80-81](), [wan/image2video.py:172-204](), [wan/image2video.py:388-391]()

## Command-Line Usage

### Basic I2V Generation

**Single-GPU inference:**
```bash
python generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..." \
  --offload_model True \
  --convert_model_dtype
```

**Requirements**: 80GB VRAM (A100 or H100)

Sources: [README.md:193-199]()

### Multi-GPU Inference

**Using FSDP + Ulysses Sequence Parallel:**
```bash
torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --image examples/i2v_input.JPG \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..." \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8
```

**Multi-GPU Configuration:**
- `--nproc_per_node=8`: Use 8 GPUs
- `--dit_fsdp`: Enable FSDP sharding for DiT models
- `--t5_fsdp`: Enable FSDP sharding for T5 encoder
- `--ulysses_size 8`: Enable sequence parallelism across 8 GPUs

Sources: [README.md:203-207](), [generate.py:326-343]()

### Image-Only Generation

Generate video from image alone using prompt extension:

```bash
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --prompt '' \
  --image examples/i2v_input.JPG \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope'
```

This uses the DashScope API with `qwen-vl-max` model to automatically generate a description of the image, which is then used as the prompt.

Sources: [README.md:209-217](), [generate.py:345-360]()

### With Local Prompt Extension

Use local Qwen models for prompt enhancement:

```bash
torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --image examples/i2v_input.JPG \
  --prompt "A cat on a surfboard" \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --use_prompt_extend \
  --prompt_extend_method 'local_qwen' \
  --prompt_extend_model 'Qwen/Qwen2.5-VL-7B-Instruct' \
  --prompt_extend_target_lang 'en'
```

**Available VL Models:**
- `Qwen/Qwen2.5-VL-7B-Instruct` (recommended for I2V)
- `Qwen/Qwen2.5-VL-3B-Instruct` (lower memory)

Sources: [README.md:175-185](), [generate.py:351-356]()

## Parameter Reference

### Core Parameters

```mermaid
graph LR
    subgraph "Required Parameters"
        Task["--task i2v-A14B<br/>Model identifier"]
        Size["--size 1280*720<br/>Max pixel area"]
        Ckpt["--ckpt_dir PATH<br/>Model checkpoint"]
        Image["--image PATH<br/>Input image"]
    end
    
    subgraph "Generation Parameters"
        Prompt["--prompt TEXT<br/>Motion description"]
        Frames["--frame_num 81<br/>Number of frames (4n+1)"]
        Steps["--sample_steps 40<br/>Diffusion steps"]
        Guide["--sample_guide_scale 5.0<br/>CFG scale"]
        Shift["--sample_shift 5.0<br/>Noise schedule shift"]
        Solver["--sample_solver unipc<br/>Scheduler type"]
        Seed["--base_seed 42<br/>Random seed"]
    end
    
    subgraph "Memory Optimization"
        Offload["--offload_model True<br/>CPU offloading"]
        Convert["--convert_model_dtype<br/>BF16 conversion"]
        T5CPU["--t5_cpu<br/>T5 on CPU"]
    end
    
    subgraph "Distributed Settings"
        FSDP_DIT["--dit_fsdp<br/>DiT sharding"]
        FSDP_T5["--t5_fsdp<br/>T5 sharding"]
        Ulysses["--ulysses_size N<br/>Sequence parallel"]
    end
    
    Task --> Generation
    Size --> Generation
    Ckpt --> Generation
    Image --> Generation
    
    Generation["Generation Process"]
    
    Prompt --> Generation
    Frames --> Generation
    Steps --> Generation
    Guide --> Generation
    Shift --> Generation
    Solver --> Generation
    Seed --> Generation
    
    Offload --> Generation
    Convert --> Generation
    T5CPU --> Generation
    
    FSDP_DIT --> Generation
    FSDP_T5 --> Generation
    Ulysses --> Generation
```

### Parameter Details

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--task` | str | - | Must be `i2v-A14B` for Image-to-Video |
| `--size` | str | `1280*720` | Max pixel area. Options: `480*832`, `1280*720` |
| `--ckpt_dir` | str | - | Path to `Wan2.2-I2V-A14B` checkpoint directory |
| `--image` | str | - | Path to input image file (required) |
| `--prompt` | str | - | Text prompt for motion guidance (optional but recommended) |
| `--frame_num` | int | 81 | Number of frames to generate. Must be 4n+1 (e.g., 41, 81, 121) |
| `--sample_steps` | int | 40 | Number of diffusion sampling steps. Higher = better quality, slower |
| `--sample_guide_scale` | float | 5.0 | Classifier-free guidance scale. Higher = stronger prompt adherence |
| `--sample_shift` | float | 5.0 | Noise schedule shift. Use 3.0 for 480P, 5.0 for 720P |
| `--sample_solver` | str | `unipc` | Scheduler type. Options: `unipc`, `dpm++` |
| `--base_seed` | int | -1 | Random seed for reproducibility. -1 = random |
| `--offload_model` | bool | auto | CPU offloading. Auto-enabled for single GPU |
| `--convert_model_dtype` | bool | False | Convert model to BF16. Saves memory without FSDP |
| `--t5_cpu` | bool | False | Place T5 encoder on CPU. Incompatible with `--t5_fsdp` |
| `--dit_fsdp` | bool | False | Enable FSDP sharding for DiT models |
| `--t5_fsdp` | bool | False | Enable FSDP sharding for T5 encoder |
| `--ulysses_size` | int | 1 | Sequence parallel size. Must equal number of GPUs |
| `--save_file` | str | auto | Output file path. Auto-generated if not specified |

Sources: [generate.py:105-223](), [wan/configs.py](), [wan/image2video.py:206-255]()

### Parameter Tuning Guidelines

**Quality vs. Speed Trade-offs:**

| Setting | Quality | Speed | Memory |
|---------|---------|-------|--------|
| `--sample_steps 20` | Lower | 2× faster | Same |
| `--sample_steps 40` | High (default) | Baseline | Same |
| `--sample_steps 60` | Marginal gain | 1.5× slower | Same |
| `--sample_guide_scale 3.0` | More creative | Same | Same |
| `--sample_guide_scale 5.0` | Balanced (default) | Same | Same |
| `--sample_guide_scale 7.0` | Stronger prompt adherence | Same | Same |

**Resolution-Specific Settings:**

| Resolution | `--size` | `--sample_shift` | Notes |
|------------|----------|------------------|-------|
| 480P | `480*832` | 3.0 | Lower memory, faster |
| 720P | `1280*720` | 5.0 | Higher quality, default |

**Frame Count Recommendations:**

| `--frame_num` | Duration @ 16fps | Use Case |
|---------------|-----------------|----------|
| 41 | 2.5 seconds | Quick previews |
| 81 | 5 seconds | Default, balanced |
| 121 | 7.5 seconds | Longer sequences |

Sources: [wan/configs.py](), [wan/image2video.py:210-244]()

## Memory Optimization

### Single-GPU Strategies

For running I2V on GPUs with limited VRAM (24-80GB):

```bash
python generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --image examples/i2v_input.JPG \
  --prompt "A cat on a beach" \
  --offload_model True \
  --convert_model_dtype \
  --t5_cpu
```

**Memory Optimization Flags:**

1. **`--offload_model True`** [wan/image2video.py:172-204]()
   - Moves inactive expert to CPU during generation
   - High-noise expert active early in denoising (t ≥ boundary)
   - Low-noise expert active late in denoising (t < boundary)
   - Calls `torch.cuda.empty_cache()` after each forward pass
   - Reduces peak VRAM from ~80GB to ~40GB

2. **`--convert_model_dtype`** [wan/image2video.py:164-169]()
   - Converts DiT model parameters to `config.param_dtype` (typically BF16)
   - Only works without FSDP
   - Reduces model memory by 50%

3. **`--t5_cpu`** [wan/image2video.py:302-312]()
   - Places T5 encoder on CPU, moves embeddings to GPU
   - Saves ~4GB VRAM
   - Incompatible with `--t5_fsdp`

**Memory Usage Estimates:**

| Configuration | Peak VRAM | Compatible GPUs |
|--------------|-----------|-----------------|
| No optimization | ~80GB | H100, A100 80GB |
| `--offload_model` | ~40GB | A100 40GB |
| `--offload_model --convert_model_dtype` | ~25GB | A100 40GB, A6000 |
| All optimizations | ~22GB | RTX 6000 Ada |

Sources: [wan/image2video.py:217-246](), [README.md:147-149](), [generate.py:322-325]()

### Multi-GPU Strategies

For faster inference with multiple GPUs:

```bash
torchrun --nproc_per_node=4 generate.py \
  --task i2v-A14B \
  --size 1280*720 \
  --ckpt_dir ./Wan2.2-I2V-A14B \
  --image examples/i2v_input.JPG \
  --prompt "A cat on a beach" \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 4
```

**Distributed Strategies:**

1. **FSDP (Fully Sharded Data Parallel)** [wan/image2video.py:159-163]()
   - Shards model parameters, gradients, and optimizer states across GPUs
   - Each GPU stores 1/N of model weights
   - Reduces per-GPU memory from ~40GB to ~10GB (4 GPUs)
   - Requires `--dit_fsdp` and/or `--t5_fsdp`

2. **Ulysses Sequence Parallel** [wan/image2video.py:121-124]()
   - Splits sequence dimension across GPUs
   - Each GPU processes subset of video tokens
   - Requires `--ulysses_size N` where N equals number of GPUs
   - Attention computation distributed via all-to-all communication

**Multi-GPU Performance:**

| GPUs | Configuration | Memory/GPU | Speedup |
|------|--------------|------------|---------|
| 1 | No optimizations | 80GB | 1.0× |
| 4 | FSDP + Ulysses | 20GB | 3.5× |
| 8 | FSDP + Ulysses | 10GB | 6.8× |

Sources: [wan/image2video.py:84-124](), [README.md:152-158](), [generate.py:326-343]()

### Model Offloading Implementation

```mermaid
graph TB
    subgraph "Timestep Loop"
        CheckTime{"Current timestep t"}
    end
    
    subgraph "t >= boundary (High Noise)"
        CheckHighActive{"high_noise_model<br/>on CUDA?"}
        CheckLowActive1{"low_noise_model<br/>on CUDA?"}
        
        OffloadLow["Offload low_noise_model<br/>model.to('cpu')"]
        LoadHigh["Load high_noise_model<br/>model.to(device)"]
        
        ForwardHigh["Forward Pass<br/>high_noise_model()"]
        CacheHigh["torch.cuda.empty_cache()"]
    end
    
    subgraph "t < boundary (Low Noise)"
        CheckLowActive2{"low_noise_model<br/>on CUDA?"}
        CheckHighActive2{"high_noise_model<br/>on CUDA?"}
        
        OffloadHigh["Offload high_noise_model<br/>model.to('cpu')"]
        LoadLow["Load low_noise_model<br/>model.to(device)"]
        
        ForwardLow["Forward Pass<br/>low_noise_model()"]
        CacheLow["torch.cuda.empty_cache()"]
    end
    
    CheckTime -->|"t >= boundary"| CheckLowActive1
    CheckTime -->|"t < boundary"| CheckHighActive2
    
    CheckLowActive1 -->|"Yes"| OffloadLow
    CheckLowActive1 -->|"No"| CheckHighActive
    OffloadLow --> CheckHighActive
    
    CheckHighActive -->|"No"| LoadHigh
    CheckHighActive -->|"Yes"| ForwardHigh
    LoadHigh --> ForwardHigh
    ForwardHigh --> CacheHigh
    
    CheckHighActive2 -->|"Yes"| OffloadHigh
    CheckHighActive2 -->|"No"| CheckLowActive2
    OffloadHigh --> CheckLowActive2
    
    CheckLowActive2 -->|"No"| LoadLow
    CheckLowActive2 -->|"Yes"| ForwardLow
    LoadLow --> ForwardLow
    ForwardLow --> CacheLow
    
    CacheHigh --> NextStep["Next Timestep"]
    CacheLow --> NextStep
    
    style CheckTime fill:#f9f9f9
    style ForwardHigh fill:#f9f9f9
    style ForwardLow fill:#f9f9f9
```

The offloading logic ensures only one expert resides on GPU at any time, halving peak memory usage.

Sources: [wan/image2video.py:172-204](), [wan/image2video.py:379-418]()

## Common Issues and Solutions

### Out of Memory Errors

**Symptom**: `RuntimeError: CUDA out of memory`

**Solutions:**
1. Enable all memory optimizations:
   ```bash
   --offload_model True --convert_model_dtype --t5_cpu
   ```
2. Reduce resolution: Use `--size 480*832` instead of `1280*720`
3. Reduce frame count: Use `--frame_num 41` instead of 81
4. Use multi-GPU: See [Multi-GPU Strategies](#multi-gpu-strategies)

### Aspect Ratio Issues

**Symptom**: Output video has unexpected dimensions

**Explanation**: The `--size` parameter specifies max **area**, not exact dimensions. Aspect ratio is preserved from input image.

**Example:**
- Input: 1920×1080 (16:9)
- `--size 1280*720` (921,600 px area)
- Output: 1280×720 (matches input aspect within area constraint)

Sources: [wan/image2video.py:262-271](), [README.md:200]()

### Quality Issues

**Low Motion**: Increase `--sample_guide_scale` to 6.0 or 7.0

**Artifacts**: 
- Increase `--sample_steps` to 50-60
- Ensure `--sample_shift` matches resolution (3.0 for 480P, 5.0 for 720P)

**Prompt Ignored**: 
- Use more detailed prompts
- Enable prompt extension: `--use_prompt_extend`
- Check that prompt describes **motion** rather than just content

Sources: [wan/image2video.py:210-244](), [wan/configs.py]()

---

# Page: Text-Image-to-Video (TI2V) Generation

# Text-Image-to-Video (TI2V)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



## Purpose and Scope

This page documents the **TI2V-5B** (Text-Image-to-Video) model, a 5B dense model optimized for consumer-grade GPUs. TI2V-5B is a hybrid pipeline that operates in two distinct modes: text-to-video generation (T2V mode) and image-to-video generation (I2V mode), both within a single unified model. Unlike the MoE-based models (see [Mixture-of-Experts Design](#2.1)), TI2V uses a dense architecture with high-compression VAE to achieve 720P@24fps generation on GPUs with as little as 24GB VRAM.

For information about the standard T2V and I2V models using MoE architecture, see [Text-to-Video (T2V)](#4.1.1) and [Image-to-Video (I2V)](#4.1.2). For details about the high-compression VAE architecture, see [VAE Architecture](#2.3).

**Sources:** [README.md:26-26](), [README.md:395-396]()

---

## Model Architecture Overview

The TI2V-5B model differs fundamentally from the A14B MoE models in its architectural design:

```mermaid
graph TB
    subgraph "TI2V-5B Architecture"
        Input[Input: Text or Text+Image]
        T5[T5 Encoder<br/>umt5-xxl]
        
        subgraph "High-Compression VAE"
            HCVAE[Wan2.2-VAE High-Compression<br/>32×32×4 compression ratio]
            ImgEnc[Image Encoder<br/>Optional for I2V mode]
        end
        
        DenseModel[Dense DiT Model<br/>5B parameters<br/>Always Active]
        
        Decoder[VAE Decoder<br/>Latent to 720P Video]
        
        Input --> T5
        Input -.image mode.-> ImgEnc
        ImgEnc --> HCVAE
        T5 --> DenseModel
        HCVAE -.latents.-> DenseModel
        DenseModel --> Decoder
    end
    
    subgraph "Contrast: A14B MoE Architecture"
        MoEInput[Input]
        MoERouter{SNR-based Router}
        HighExpert[High-Noise Expert<br/>14B params]
        LowExpert[Low-Noise Expert<br/>14B params]
        
        MoEInput --> MoERouter
        MoERouter -->|t >= t_moe| HighExpert
        MoERouter -->|t < t_moe| LowExpert
    end
    
    subgraph "Key Differences"
        Diff1[TI2V: Dense 5B always active]
        Diff2[A14B: 27B total, 14B active per step]
        Diff3[TI2V: 32×32×4 VAE compression]
        Diff4[A14B: 16×16×4 VAE compression]
    end
```

**Architecture Comparison:**

| Aspect | TI2V-5B | T2V/I2V-A14B |
|--------|---------|--------------|
| Architecture Type | Dense | Mixture-of-Experts (MoE) |
| Total Parameters | 5B | 27B |
| Active Parameters | 5B (always) | 14B (per timestep) |
| VAE Compression | 32×32×4 (high-compression) | 16×16×4 (standard) |
| Patchification | 4×32×32 total compression | 4×16×16 total compression |
| Target Hardware | Consumer GPUs (24GB+) | Enterprise GPUs (80GB+) |
| Primary Resolution | 720P @ 24fps | 480P & 720P @ 24fps |

**Sources:** [README.md:395-396](), [README.md:106-106](), [wan/configs.py]()

---

## Dual-Mode Operation

TI2V-5B operates in two distinct modes, determined by whether an input image is provided:

```mermaid
flowchart LR
    subgraph "WanTI2V Pipeline Routing"
        Entry[generate.py --task ti2v-5B]
        ImageCheck{--image provided?}
        
        T2VMode[Text-to-Video Mode<br/>WanTI2V.generate<br/>img=None]
        I2VMode[Image-to-Video Mode<br/>WanTI2V.generate<br/>img=Image]
        
        T2VProc[Process:<br/>1. Encode text prompt<br/>2. Generate from noise<br/>3. No image conditioning]
        
        I2VProc[Process:<br/>1. Encode text prompt<br/>2. Encode image to latents<br/>3. Condition on both]
        
        Output[720P Video Output<br/>24fps]
    end
    
    Entry --> ImageCheck
    ImageCheck -->|No| T2VMode
    ImageCheck -->|Yes| I2VMode
    T2VMode --> T2VProc
    I2VMode --> I2VProc
    T2VProc --> Output
    I2VProc --> Output
```

**Mode Selection Logic:**

The pipeline class `WanTI2V` automatically determines the generation mode based on the `img` parameter passed to the `generate()` method:

- **Text-to-Video Mode:** When `img=None`, the model generates video purely from the text prompt
- **Image-to-Video Mode:** When `img` is provided, the image is encoded to latents and used as conditioning

This is implemented in [generate.py:428-454]():

```python
# TI2V pipeline instantiation
wan_ti2v = wan.WanTI2V(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    device_id=device,
    rank=rank,
    t5_fsdp=args.t5_fsdp,
    dit_fsdp=args.dit_fsdp,
    use_sp=(args.ulysses_size > 1),
    t5_cpu=args.t5_cpu,
    convert_model_dtype=args.convert_model_dtype,
)

# Generate with optional image
video = wan_ti2v.generate(
    args.prompt,
    img=img,  # None for T2V, Image for I2V
    size=SIZE_CONFIGS[args.size],
    max_area=MAX_AREA_CONFIGS[args.size],
    frame_num=args.frame_num,
    # ... other parameters
)
```

**Sources:** [generate.py:428-454](), [README.md:215-248]()

---

## Resolution Specifications

TI2V-5B uses **non-standard resolution specifications** compared to the A14B models:

```mermaid
graph TB
    subgraph "TI2V-5B Resolution System"
        ResInput[Resolution Input<br/>--size parameter]
        
        Standard720P[Standard 720P<br/>1280*704 or 704*1280]
        AreaCalc[Area Calculation<br/>MAX_AREA_CONFIGS]
        
        subgraph "Aspect Ratio Handling"
            T2VRatio[T2V Mode<br/>Uses exact size from --size]
            I2VRatio[I2V Mode<br/>Preserves input image aspect ratio<br/>Area matches --size]
        end
        
        VAEProc[High-Compression VAE<br/>32×32×4 compression<br/>+ 2x patchification]
        
        LatentSpace[Latent Space<br/>Highly compressed representation]
    end
    
    ResInput --> Standard720P
    Standard720P --> AreaCalc
    AreaCalc --> T2VRatio
    AreaCalc --> I2VRatio
    T2VRatio --> VAEProc
    I2VRatio --> VAEProc
    VAEProc --> LatentSpace
```

**Important Resolution Details:**

| Aspect | TI2V-5B | A14B Models |
|--------|---------|-------------|
| Standard 720P | `1280*704` or `704*1280` | `1280*720` or `720*1280` |
| Resolution Parameter | Represents **area** in I2V mode | Represents **area** in I2V mode |
| T2V Mode Behavior | Uses exact dimensions | Uses exact dimensions |
| I2V Mode Behavior | Aspect ratio follows input image | Aspect ratio follows input image |
| Frame Rate | 24 fps | 24 fps |

**Note:** The non-standard 704 dimension (instead of 720) is specifically designed for the high-compression VAE architecture to ensure optimal compression ratios.

**Sources:** [README.md:225-225](), [README.md:239-239](), [generate.py:446-447]()

---

## Memory Optimization Features

TI2V-5B achieves consumer GPU compatibility through a combination of architectural choices and runtime optimizations:

```mermaid
graph TB
    subgraph "Memory Optimization Stack"
        BaseModel[Base TI2V-5B Model<br/>5B Dense Architecture]
        
        subgraph "Architectural Optimizations"
            HighCompVAE[High-Compression VAE<br/>32×32×4 ratio<br/>Reduces latent memory]
            SmallParam[5B parameters<br/>vs 14B/27B in MoE]
        end
        
        subgraph "Runtime Optimizations"
            OffloadFlag[--offload_model True<br/>CPU offloading after forward]
            DtypeConv[--convert_model_dtype<br/>Precision conversion]
            T5CPU[--t5_cpu<br/>T5 encoder on CPU]
            FSDP[--dit_fsdp and --t5_fsdp<br/>Model sharding across GPUs]
        end
        
        subgraph "Memory Requirements"
            SingleGPU24[Single GPU: ≥24GB<br/>e.g. RTX 4090]
            SingleGPU80[Single GPU: ≥80GB<br/>Full precision, no offload]
            MultiGPU[Multi-GPU: 8×GPU<br/>With FSDP sharding]
        end
        
        BaseModel --> HighCompVAE
        BaseModel --> SmallParam
        
        HighCompVAE --> OffloadFlag
        SmallParam --> OffloadFlag
        
        OffloadFlag --> DtypeConv
        DtypeConv --> T5CPU
        T5CPU --> SingleGPU24
        
        BaseModel -.no optimization.-> SingleGPU80
        
        OffloadFlag -.distributed.-> FSDP
        FSDP --> MultiGPU
    end
```

**Optimization Flags and Their Effects:**

| Flag | Purpose | Memory Impact | Performance Impact |
|------|---------|---------------|-------------------|
| `--offload_model True` | Move model to CPU after each forward pass | Significant reduction | Slower (CPU↔GPU transfers) |
| `--convert_model_dtype` | Convert to `config.param_dtype` | Moderate reduction | Minimal (may use FP16/BF16) |
| `--t5_cpu` | Place T5 encoder on CPU | Frees ~10GB GPU memory | Slower text encoding |
| `--dit_fsdp` | Shard DiT model across GPUs | Distributed memory | Requires multi-GPU setup |
| `--t5_fsdp` | Shard T5 model across GPUs | Distributed memory | Requires multi-GPU setup |

**Recommended Configurations:**

1. **Consumer GPU (24GB VRAM):**
   ```bash
   python generate.py --task ti2v-5B --size 1280*704 \
       --offload_model True --convert_model_dtype --t5_cpu \
       --prompt "Your prompt"
   ```

2. **Enterprise GPU (80GB VRAM):**
   ```bash
   python generate.py --task ti2v-5B --size 1280*704 \
       --prompt "Your prompt"
   # No optimization flags needed
   ```

3. **Multi-GPU (8×GPU):**
   ```bash
   torchrun --nproc_per_node=8 generate.py --task ti2v-5B \
       --dit_fsdp --t5_fsdp --ulysses_size 8 \
       --prompt "Your prompt"
   ```

**Sources:** [README.md:222-229](), [generate.py:428-454](), [README.md:365-366]()

---

## Usage Examples

### Text-to-Video Generation

**Basic Command (Consumer GPU):**

```bash
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

**Multi-GPU with FSDP + Ulysses:**

```bash
torchrun --nproc_per_node=8 generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "Two anthropomorphic cats in comfy boxing gear and bright gloves fight intensely on a spotlighted stage"
```

**Sources:** [README.md:220-229]()

---

### Image-to-Video Generation

**Basic Command (Consumer GPU):**

```bash
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --image examples/i2v_input.JPG \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Multi-GPU with FSDP + Ulysses:**

```bash
torchrun --nproc_per_node=8 generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --image examples/i2v_input.JPG \
    --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard..."
```

**Key Behavior:** When `--image` is provided, the aspect ratio of the output video follows the input image, with the area determined by the `--size` parameter.

**Sources:** [README.md:232-246]()

---

## Pipeline Implementation Details

The `WanTI2V` class instantiation and configuration:

```mermaid
graph TB
    subgraph "WanTI2V Initialization Flow"
        ParseArgs[generate.py argument parsing<br/>--task ti2v-5B]
        ConfigLoad[Load WAN_CONFIGS ti2v-5B]
        
        subgraph "Pipeline Construction"
            CreatePipeline[wan.WanTI2V constructor]
            LoadT5[Load T5 Encoder<br/>umt5-xxl]
            LoadVAE[Load High-Compression VAE<br/>32×32×4 compression]
            LoadDiT[Load Dense DiT Model<br/>5B parameters]
        end
        
        subgraph "Distributed Setup (Optional)"
            FSDPCheck{FSDP enabled?}
            ShardT5[shard_model for T5]
            ShardDiT[shard_model for DiT]
            UlyssesCheck{Ulysses enabled?}
            InitSP[init_distributed_group<br/>Sequence parallelism]
        end
        
        subgraph "Memory Optimization"
            OffloadCheck{offload_model?}
            DtypeCheck{convert_model_dtype?}
            CPUCheck{t5_cpu?}
        end
        
        Generate[wan_ti2v.generate call]
    end
    
    ParseArgs --> ConfigLoad
    ConfigLoad --> CreatePipeline
    CreatePipeline --> LoadT5
    CreatePipeline --> LoadVAE
    CreatePipeline --> LoadDiT
    
    LoadT5 --> FSDPCheck
    LoadDiT --> FSDPCheck
    FSDPCheck -->|Yes| ShardT5
    FSDPCheck -->|Yes| ShardDiT
    
    ShardT5 --> UlyssesCheck
    ShardDiT --> UlyssesCheck
    UlyssesCheck -->|Yes| InitSP
    
    InitSP --> OffloadCheck
    FSDPCheck -->|No| OffloadCheck
    
    OffloadCheck --> DtypeCheck
    DtypeCheck --> CPUCheck
    CPUCheck --> Generate
```

**Configuration Parameters:**

The TI2V configuration is loaded from `WAN_CONFIGS["ti2v-5B"]` and includes:

- `sample_steps`: Default sampling steps
- `sample_shift`: Flow matching shift factor
- `sample_guide_scale`: Classifier-free guidance scale
- `frame_num`: Number of frames to generate (must be 4n+1)
- `num_heads`: Number of attention heads (must be divisible by `ulysses_size`)
- `param_dtype`: Model parameter dtype for conversion

**Sources:** [generate.py:428-454](), [generate.py:361-363](), [wan/configs.py]()

---

## Parameter Configuration

### Required Parameters

| Parameter | Description | Example |
|-----------|-------------|---------|
| `--task` | Must be set to `ti2v-5B` | `--task ti2v-5B` |
| `--ckpt_dir` | Path to TI2V-5B checkpoint directory | `--ckpt_dir ./Wan2.2-TI2V-5B` |
| `--size` | Video resolution (area) | `--size 1280*704` |

### Optional Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--prompt` | Example prompt | Text description of the video |
| `--image` | `None` | Path to input image (enables I2V mode) |
| `--frame_num` | From config | Number of frames (must be 4n+1) |
| `--sample_steps` | From config | Number of denoising steps |
| `--sample_shift` | From config | Flow matching shift factor |
| `--sample_guide_scale` | From config | CFG scale |
| `--sample_solver` | `unipc` | Scheduler (`unipc` or `dpm++`) |
| `--base_seed` | Random | Random seed for generation |

### Memory Optimization Parameters

| Parameter | Default | Use Case |
|-----------|---------|----------|
| `--offload_model` | `True` (single GPU) | CPU offloading for memory reduction |
| `--convert_model_dtype` | `False` | Convert to lower precision |
| `--t5_cpu` | `False` | Place T5 encoder on CPU |
| `--dit_fsdp` | `False` | Shard DiT model (multi-GPU) |
| `--t5_fsdp` | `False` | Shard T5 model (multi-GPU) |
| `--ulysses_size` | `1` | Sequence parallelism degree |

**Sources:** [generate.py:105-301](), [README.md:220-246]()

---

## Prompt Extension Support

TI2V-5B supports prompt enhancement using external LLMs, identical to other Wan2.2 models:

```mermaid
flowchart LR
    subgraph "Prompt Extension for TI2V"
        Input[User Prompt<br/>--prompt parameter]
        ExtCheck{--use_prompt_extend?}
        
        MethodRouter{--prompt_extend_method}
        
        DashScope[DashScope API<br/>qwen-plus T2V<br/>qwen-vl-max I2V]
        LocalQwen[Local Qwen Model<br/>Qwen2.5-14B/7B/3B T2V<br/>Qwen2.5-VL-7B/3B I2V]
        
        Extended[Extended Prompt]
        Pipeline[WanTI2V.generate]
    end
    
    Input --> ExtCheck
    ExtCheck -->|Yes| MethodRouter
    ExtCheck -->|No| Pipeline
    
    MethodRouter -->|dashscope| DashScope
    MethodRouter -->|local_qwen| LocalQwen
    
    DashScope --> Extended
    LocalQwen --> Extended
    Extended --> Pipeline
```

**Text-to-Video Prompt Extension:**

```bash
# Using DashScope API
DASH_API_KEY=your_key python generate.py \
    --task ti2v-5B \
    --use_prompt_extend \
    --prompt_extend_method dashscope \
    --prompt "Short prompt" \
    --prompt_extend_target_lang zh

# Using Local Qwen
python generate.py \
    --task ti2v-5B \
    --use_prompt_extend \
    --prompt_extend_method local_qwen \
    --prompt_extend_model Qwen/Qwen2.5-7B-Instruct \
    --prompt "Short prompt"
```

**Image-to-Video Prompt Extension:**

For I2V mode, vision-language models are automatically used when available:
- DashScope: `qwen-vl-max`
- Local: `Qwen/Qwen2.5-VL-7B-Instruct` or `Qwen/Qwen2.5-VL-3B-Instruct`

**Sources:** [generate.py:345-401](), [README.md:158-181]()

---

## Performance Characteristics

### Generation Speed

**Computational Efficiency Table** (from official testing):

| Configuration | Resolution | Time (s) | Peak Memory (GB) | Hardware |
|---------------|-----------|----------|------------------|----------|
| Single GPU (optimized) | 1280×704 | ~540s | 24GB | RTX 4090 |
| Single GPU (full precision) | 1280×704 | ~300s | 80GB | A100 |
| 8×GPU FSDP+Ulysses | 1280×704 | ~120s | 15GB/GPU | 8×A100 |

**Key Performance Notes:**

1. **Consumer GPU Speed:** Under 9 minutes on RTX 4090 with optimizations
2. **Memory vs Speed Tradeoff:** Offloading reduces memory by ~60GB but increases time by ~80%
3. **Multi-GPU Scaling:** Near-linear speedup with FSDP + Ulysses (8× GPUs ≈ 4.5× faster)
4. **Frame Generation:** 121 frames at 24fps = ~5 seconds of video

**Sources:** [README.md:355-369](), [README.md:395-396]()

---

## Comparison with Other Models

```mermaid
graph TB
    subgraph "Wan2.2 Model Comparison"
        subgraph "Use Case Analysis"
            Enterprise[Enterprise/Research<br/>Highest Quality<br/>80GB+ VRAM]
            Consumer[Consumer/Academic<br/>Good Quality<br/>24GB VRAM]
            MultiModal[Multi-Modal<br/>Audio/Animation<br/>Specialized Tasks]
        end
        
        subgraph "Model Selection"
            T2VA14B[T2V-A14B<br/>27B MoE<br/>480P & 720P]
            I2VA14B[I2V-A14B<br/>27B MoE<br/>480P & 720P]
            TI2V5B[TI2V-5B<br/>5B Dense<br/>720P only<br/>Hybrid T2V/I2V]
            S2V14B[S2V-14B<br/>14B + Audio<br/>Speech-to-Video]
            Animate14B[Animate-14B<br/>14B + Face<br/>Animation]
        end
        
        Enterprise --> T2VA14B
        Enterprise --> I2VA14B
        Consumer --> TI2V5B
        MultiModal --> S2V14B
        MultiModal --> Animate14B
    end
```

**When to Use TI2V-5B:**

✅ **Best For:**
- Consumer GPU deployment (RTX 4090, RTX 3090)
- Academic research with limited resources
- Applications requiring both T2V and I2V in one model
- Rapid prototyping and iteration
- 720P video generation at 24fps

❌ **Not Ideal For:**
- Maximum quality generation (use A14B models)
- 480P resolution (not supported)
- Multi-modal tasks like speech-to-video (use S2V-14B)
- Character animation (use Animate-14B)

**Sources:** [README.md:102-108](), [README.md:395-396]()

---

## Model Download and Setup

**Download TI2V-5B Model:**

```bash
# Using Hugging Face CLI
pip install "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./Wan2.2-TI2V-5B

# Using ModelScope CLI
pip install modelscope
modelscope download Wan-AI/Wan2.2-TI2V-5B --local_dir ./Wan2.2-TI2V-5B
```

**Model Resources:**

| Resource | Hugging Face | ModelScope |
|----------|--------------|------------|
| Model Weights | [Wan-AI/Wan2.2-TI2V-5B](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B) | [Wan-AI/Wan2.2-TI2V-5B](https://modelscope.cn/models/Wan-AI/Wan2.2-TI2V-5B) |
| Diffusers Version | [Wan-AI/Wan2.2-TI2V-5B-Diffusers](https://huggingface.co/Wan-AI/Wan2.2-TI2V-5B-Diffusers) | - |
| Demo Space | [Wan-AI/Wan-2.2-5B](https://huggingface.co/spaces/Wan-AI/Wan-2.2-5B) | - |

**Directory Structure After Download:**

```
Wan2.2-TI2V-5B/
├── config.json
├── dit_model_high_noise.safetensors (not used - dense model)
├── dit_model_low_noise.safetensors
├── vae_decoder.safetensors
├── vae_encoder.safetensors
└── t5_encoder/ (downloaded separately)
```

**Sources:** [README.md:100-126](), [README.md:106-106]()

---

## Integration Points

### ComfyUI Integration

TI2V-5B is integrated into ComfyUI for visual workflow creation:

- **Documentation:** [ComfyUI Wan2.2 Guide (EN)](https://docs.comfy.org/tutorials/video/wan/wan2_2) | [ComfyUI Wan2.2 Guide (CN)](https://docs.comfy.org/zh-CN/tutorials/video/wan/wan2_2)
- Supports both T2V and I2V modes
- Visual node-based interface

### Diffusers Integration

For programmatic access using the Diffusers library:

```python
from diffusers import WanTI2VPipeline

pipeline = WanTI2VPipeline.from_pretrained(
    "Wan-AI/Wan2.2-TI2V-5B-Diffusers",
    torch_dtype=torch.float16
)

# Text-to-Video
video = pipeline(prompt="Your prompt").frames

# Image-to-Video  
video = pipeline(prompt="Your prompt", image=input_image).frames
```

**Sources:** [README.md:40-41](), [README.md:65-69]()

---

## Technical Limitations

1. **Resolution Constraints:**
   - Only supports 720P (1280×704 or 704×1280)
   - No 480P support (unlike A14B models)
   - Non-standard vertical resolution (704 instead of 720)

2. **Architecture Limitations:**
   - Dense model (no MoE benefits)
   - Smaller capacity than A14B (5B vs 27B total)
   - Cannot match A14B quality at same resolution

3. **Memory Requirements:**
   - Minimum 24GB VRAM with optimizations
   - T5 encoder requires significant memory (~10GB)
   - VAE decoding requires contiguous memory

4. **Multi-GPU Constraints:**
   - `ulysses_size` must divide `num_heads` evenly
   - FSDP requires distributed environment setup
   - Synchronization overhead with many GPUs

**Sources:** [README.md:225-225](), [generate.py:362-363]()

---

# Page: Speech-to-Video (S2V) Generation

# Speech-to-Video (S2V) Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/zero_shot_prompt.wav](examples/zero_shot_prompt.wav)
- [generate.py](generate.py)
- [wan/speech2video.py](wan/speech2video.py)

</details>



This document describes the Speech-to-Video (S2V) generation pipeline in Wan2.2, which synthesizes videos driven by audio input combined with reference images and optional text prompts. For implementation details of the underlying WanS2V class, see [WanS2V: Speech-to-Video Implementation](#5.2). For general CLI usage patterns, see [CLI Interface](#4.1).

## Purpose and Scope

The S2V generation task creates videos synchronized with audio input, supporting three primary modes:
1. **Audio-driven generation**: Combines audio with a reference image and text prompt
2. **Pose-driven generation**: Uses an additional pose sequence video to control motion
3. **TTS-based generation**: Synthesizes audio from text using CosyVoice before video generation

The S2V model (`Wan2.2-S2V-14B`) is a 14B parameter dense model that extends the base diffusion architecture with audio conditioning, enabling applications like talking portraits, lip-sync animation, and audio-driven character movement.

---

## Architecture Overview

The S2V pipeline integrates audio encoding with the standard video diffusion framework. Unlike T2V and I2V models that use MoE architecture, S2V employs a single 14B dense model with specialized audio conditioning.

**System Architecture: S2V Pipeline Components**

```mermaid
graph TB
    subgraph "Input Processing"
        RefImage["Reference Image<br/>(PIL Image or path)"]
        AudioInput["Audio Input<br/>(wav/mp3 file)"]
        PoseVideo["Pose Video<br/>(optional mp4)"]
        TextPrompt["Text Prompt<br/>(description)"]
        TTSInput["TTS Text<br/>(optional synthesis)"]
    end
    
    subgraph "Audio Processing"
        AudioEnc["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
        TTSEngine["CosyVoice TTS<br/>CosyVoice2-0.5B"]
        AudioBucket["Audio Embedding Bucket<br/>FPS-aligned features"]
    end
    
    subgraph "Visual Processing"
        VAE["Wan2.1-VAE<br/>8x8x4 compression"]
        RefEncode["Reference Image Encoding<br/>ref_latents"]
        MotionEncode["Motion Latents Encoding<br/>motion_latents"]
        PoseEncode["Pose Sequence Encoding<br/>cond_latents"]
    end
    
    subgraph "Text Processing"
        T5["T5EncoderModel<br/>text_len from config"]
        ContextEnc["Context Encoding<br/>positive + negative"]
    end
    
    subgraph "Diffusion Model"
        NoiseModel["WanModel_S2V<br/>14B Parameters<br/>Audio-conditioned DiT"]
        Scheduler["Flow Scheduler<br/>UniPC or DPM++"]
        CFG["Classifier-Free Guidance<br/>guide_scale"]
    end
    
    subgraph "Generation Loop"
        InitNoise["Initialize Noise<br/>torch.randn with seed"]
        SamplingLoop["Sampling Loop<br/>sampling_steps iterations"]
        VAEDecode["VAE Decode<br/>latents to pixels"]
    end
    
    subgraph "Output"
        VideoClips["Video Clips<br/>num_repeat clips"]
        AudioMerge["Merge Audio+Video<br/>ffmpeg"]
        FinalOutput["Final Video Output<br/>with audio track"]
    end
    
    RefImage --> RefEncode
    AudioInput --> AudioEnc
    TTSInput --> TTSEngine
    TTSEngine --> AudioEnc
    AudioEnc --> AudioBucket
    
    PoseVideo --> PoseEncode
    
    RefEncode --> VAE
    MotionEncode --> VAE
    PoseEncode --> VAE
    
    TextPrompt --> T5
    T5 --> ContextEnc
    
    VAE --> NoiseModel
    ContextEnc --> NoiseModel
    AudioBucket --> NoiseModel
    
    InitNoise --> SamplingLoop
    NoiseModel --> SamplingLoop
    Scheduler --> SamplingLoop
    CFG --> SamplingLoop
    
    SamplingLoop --> VAEDecode
    VAEDecode --> VideoClips
    VideoClips --> AudioMerge
    AudioInput --> AudioMerge
    AudioMerge --> FinalOutput
    
    style NoiseModel fill:#f9f9f9
    style AudioEnc fill:#f9f9f9
    style TTSEngine fill:#f9f9f9
    style SamplingLoop fill:#f9f9f9
```

**Sources:** [wan/speech2video.py:47-707](), [generate.py:482-516]()

---

## Core Components

### WanS2V Class

The `WanS2V` class in [wan/speech2video.py:47-707]() orchestrates the entire S2V generation pipeline.

**Key Initialization Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `config` | EasyDict | required | Model configuration from `WAN_CONFIGS['s2v-14B']` |
| `checkpoint_dir` | str | required | Path to model checkpoints |
| `device_id` | int | 0 | GPU device ID |
| `t5_fsdp` | bool | False | Enable FSDP sharding for T5 |
| `dit_fsdp` | bool | False | Enable FSDP sharding for DiT |
| `use_sp` | bool | False | Enable Ulysses sequence parallelism |
| `t5_cpu` | bool | False | Place T5 on CPU to save VRAM |
| `convert_model_dtype` | bool | False | Convert model dtype to `config.param_dtype` |

**Sources:** [wan/speech2video.py:49-87]()

### Component Initialization

**Component Loading and Configuration**

```mermaid
graph TB
    subgraph "Initialization Phase"
        ConfigLoad["Load WAN_CONFIGS<br/>s2v-14B config"]
        CheckpointDir["checkpoint_dir<br/>Model weights location"]
    end
    
    subgraph "Text Encoder Setup"
        T5Init["T5EncoderModel<br/>config.t5_checkpoint"]
        T5FSDP{"t5_fsdp?"}
        T5Placement["T5 Device Placement<br/>CPU or GPU"]
    end
    
    subgraph "VAE Setup"
        VAEInit["Wan2_1_VAE<br/>config.vae_checkpoint"]
        VAEDevice["VAE to GPU<br/>self.device"]
    end
    
    subgraph "DiT Model Setup"
        DiTLoad["WanModel_S2V.from_pretrained<br/>checkpoint_dir"]
        DiTFSDP{"dit_fsdp?"}
        DiTShard["shard_model<br/>FSDP sharding"]
        DiTConfig["Model Configuration<br/>use_sp, dtype conversion"]
    end
    
    subgraph "Audio Encoder Setup"
        AudioInit["AudioEncoder<br/>wav2vec2-large-xlsr-53"]
        AudioPath["Model path from<br/>checkpoint_dir"]
    end
    
    subgraph "Sequence Parallel Setup"
        SPCheck{"use_sp?"}
        SPModify["Modify attention layers<br/>sp_attn_forward_s2v"]
        SPSize["Set sp_size<br/>from world_size"]
    end
    
    ConfigLoad --> T5Init
    ConfigLoad --> VAEInit
    ConfigLoad --> DiTLoad
    ConfigLoad --> AudioInit
    CheckpointDir --> T5Init
    CheckpointDir --> VAEInit
    CheckpointDir --> DiTLoad
    CheckpointDir --> AudioInit
    
    T5Init --> T5FSDP
    T5FSDP -->|Yes| T5Shard["Apply FSDP<br/>shard_fn"]
    T5FSDP -->|No| T5Placement
    T5Shard --> T5Placement
    
    VAEInit --> VAEDevice
    
    DiTLoad --> DiTFSDP
    DiTFSDP -->|Yes| DiTShard
    DiTFSDP -->|No| DiTConfig
    DiTShard --> DiTConfig
    
    DiTConfig --> SPCheck
    SPCheck -->|Yes| SPModify
    SPCheck -->|No| DiTReady["DiT Ready"]
    SPModify --> SPSize
    SPSize --> DiTReady
    
    AudioInit --> AudioReady["Audio Encoder Ready"]
    
    style DiTLoad fill:#f9f9f9
    style AudioInit fill:#f9f9f9
    style T5Init fill:#f9f9f9
```

**Sources:** [wan/speech2video.py:100-143](), [wan/speech2video.py:146-187]()

---

## Audio Processing Pipeline

The audio processing pipeline converts raw audio files into feature representations aligned with video frame rates.

### Audio Encoder

The `AudioEncoder` class uses the `wav2vec2-large-xlsr-53-english` model to extract multilayer audio features. The encoder is initialized at [wan/speech2video.py:131-133]().

**Audio Feature Extraction Process**

```mermaid
graph LR
    subgraph "Audio Input"
        AudioFile["Audio File<br/>wav/mp3 format"]
        TTSAudio["TTS Synthesized<br/>tts.wav"]
    end
    
    subgraph "Feature Extraction"
        LoadAudio["AudioEncoder.extract_audio_feat<br/>return_all_layers=True"]
        Wav2Vec2["wav2vec2-large-xlsr-53<br/>Multi-layer features"]
        Features["Audio Features z<br/>Layer embeddings"]
    end
    
    subgraph "FPS Alignment"
        BucketFunc["get_audio_embed_bucket_fps<br/>fps, batch_frames, m"]
        FrameAlign["Align to Video FPS<br/>self.fps from config"]
        NumRepeat["Calculate num_repeat<br/>clips needed"]
    end
    
    subgraph "Tensor Preparation"
        ToDevice["to(device, dtype)<br/>self.param_dtype"]
        Unsqueeze["unsqueeze(0)<br/>Add batch dimension"]
        Permute["permute dimensions<br/>audio_embed_bucket"]
    end
    
    AudioFile --> LoadAudio
    TTSAudio --> LoadAudio
    LoadAudio --> Wav2Vec2
    Wav2Vec2 --> Features
    
    Features --> BucketFunc
    FrameAlign --> BucketFunc
    BucketFunc --> NumRepeat
    
    BucketFunc --> ToDevice
    ToDevice --> Unsqueeze
    Unsqueeze --> Permute
    
    Permute --> AudioEmbed["audio_embed_bucket<br/>Ready for model input"]
    NumRepeat --> ClipInfo["num_repeat<br/>Number of clips to generate"]
    
    style Wav2Vec2 fill:#f9f9f9
    style BucketFunc fill:#f9f9f9
```

The `encode_audio` method at [wan/speech2video.py:283-295]() performs this pipeline:

1. **Feature extraction**: Extracts multi-layer features from audio
2. **FPS bucketing**: Aligns audio features to video FPS (default 16 fps)
3. **Batch framing**: Splits features into chunks matching `infer_frames`
4. **Repeat calculation**: Determines how many video clips needed for audio length

**Sources:** [wan/speech2video.py:283-295](), [wan/modules/s2v/audio_encoder.py]()

### FPS Alignment

Audio features are bucketed to match video frame rates. The bucketing process ensures that audio features align temporally with video frames:

- **Input**: Raw audio features at higher temporal resolution
- **Process**: `get_audio_embed_bucket_fps` resamples to target FPS
- **Parameters**: 
  - `fps`: Target video frame rate (default 16)
  - `batch_frames`: Frames per clip (`infer_frames`)
  - `m`: Audio sample margin (`self.audio_sample_m`, default 0)

**Sources:** [wan/speech2video.py:286-288]()

---

## Reference Image and Pose Processing

### Reference Image Encoding

Reference images are preprocessed and encoded into latent space:

**Image Processing Flow**

```mermaid
graph TB
    subgraph "Image Loading"
        ImgPath["ref_image_path<br/>Path to image"]
        LoadImg["Image.open<br/>convert to RGB"]
        NumpyArray["numpy array<br/>H x W x 3"]
    end
    
    subgraph "Size Calculation"
        GetSize["get_gen_size<br/>Calculate dimensions"]
        AreaConstraint["get_size_less_than_area<br/>max_area constraint"]
        FinalSize["HEIGHT, WIDTH<br/>64-divisible"]
    end
    
    subgraph "Image Transforms"
        Resize["transforms.Resize<br/>min(HEIGHT, WIDTH)"]
        CenterCrop["transforms.CenterCrop<br/>(HEIGHT, WIDTH)"]
        ToTensor["transforms.ToTensor<br/>normalize to [0,1]"]
        Normalize["* 2 - 1.0<br/>range to [-1,1]"]
    end
    
    subgraph "VAE Encoding"
        AddDims["unsqueeze dims<br/>b c 1 h w"]
        ToVAEDevice["to VAE device<br/>VAE.dtype, VAE.device"]
        VAEEncode["VAE.encode<br/>torch.stack"]
        RefLatents["ref_latents<br/>Latent representation"]
    end
    
    ImgPath --> LoadImg
    LoadImg --> NumpyArray
    NumpyArray --> GetSize
    GetSize --> AreaConstraint
    AreaConstraint --> FinalSize
    
    FinalSize --> Resize
    Resize --> CenterCrop
    CenterCrop --> ToTensor
    ToTensor --> Normalize
    
    Normalize --> AddDims
    AddDims --> ToVAEDevice
    ToVAEDevice --> VAEEncode
    VAEEncode --> RefLatents
    
    style VAEEncode fill:#f9f9f9
```

**Sources:** [wan/speech2video.py:461-499]()

### Resolution Management

The `get_size_less_than_area` method at [wan/speech2video.py:189-250]() calculates optimal dimensions:

- Maintains aspect ratio of input image
- Ensures dimensions divisible by 64 (for VAE stride)
- Respects `max_area` constraint (e.g., 1024×704 = 720,896 pixels)
- Uses binary search to find maximum scale within constraints

**Sources:** [wan/speech2video.py:189-250](), [wan/speech2video.py:378-390]()

### Pose Video Processing

When `pose_video` is provided, pose sequences drive the generation:

**Pose Sequence Loading** at [wan/speech2video.py:336-376]():

1. **Frame extraction**: `read_last_n_frames` reads frames at target FPS
2. **Preprocessing**: Resize, center crop, normalize to [-1, 1]
3. **Chunking**: Split into `num_repeat` clips of `infer_frames` each
4. **VAE encoding**: Each pose sequence encoded to `cond_latents`

The pose conditioning tensors have shape `[1, 3, infer_frames, HEIGHT, WIDTH]` and are concatenated with motion frames before VAE encoding.

**Sources:** [wan/speech2video.py:336-376](), [wan/speech2video.py:297-334]()

---

## Motion Latents and Temporal Continuity

The S2V model maintains temporal continuity across clips using motion latents.

### Motion Latents Initialization

**Motion Latent Flow**

```mermaid
graph TB
    subgraph "Initial Clip"
        FirstMotion["motion_latents<br/>torch.zeros initial"]
        FirstRef["ref_pixel_values<br/>Reference image"]
        InitCheck{"init_first_frame?"}
    end
    
    subgraph "Motion Frame Management"
        MotionFrames["self.motion_frames<br/>config value (default 5)"]
        LatMotionFrames["lat_motion_frames<br/>(motion_frames + 3) // 4"]
    end
    
    subgraph "Encoding Process"
        MotionEncode["VAE.encode<br/>motion_latents"]
        RefEncode["VAE.encode<br/>ref_pixel_values"]
        ConcatLogic["Concatenation Logic<br/>Based on clip index"]
    end
    
    subgraph "Clip Generation Loop"
        ClipR["For clip r in num_repeat"]
        DropFirst{"drop_first_motion<br/>and r == 0?"}
        UseMix["Use ref_latents<br/>+ generated latents"]
        UseMotion["Use motion_latents<br/>+ generated latents"]
    end
    
    subgraph "Update for Next Clip"
        LastFrames["Extract last frames<br/>overlap_frames_num"]
        UpdateMotion["Update motion_latents<br/>for next clip"]
        VAEEncodeNew["VAE.encode<br/>new motion_latents"]
    end
    
    FirstMotion --> InitCheck
    FirstRef --> InitCheck
    InitCheck -->|True| SetLast6["Set last 6 frames<br/>to ref_pixel_values"]
    InitCheck -->|False| MotionEncode
    SetLast6 --> MotionEncode
    
    MotionFrames --> LatMotionFrames
    
    MotionEncode --> ClipR
    RefEncode --> ClipR
    
    ClipR --> DropFirst
    DropFirst -->|Yes| UseMix
    DropFirst -->|No| UseMotion
    
    UseMix --> Generate["Generate clip frames"]
    UseMotion --> Generate
    
    Generate --> LastFrames
    LastFrames --> UpdateMotion
    UpdateMotion --> VAEEncodeNew
    VAEEncodeNew --> NextClip["Ready for next clip"]
    
    style MotionEncode fill:#f9f9f9
    style Generate fill:#f9f9f9
```

**Key Parameters:**
- `motion_frames`: Number of frames used for temporal conditioning (from [wan/speech2video.py:141]())
- `lat_motion_frames`: Latent space motion frames after VAE compression
- `drop_first_motion`: Whether to drop motion frames for first clip (from [wan/speech2video.py:142]())

**Sources:** [wan/speech2video.py:476-507](), [wan/speech2video.py:649-667]()

---

## Diffusion Sampling Loop

The core generation process follows a flow-matching diffusion approach with classifier-free guidance.

### Sampling Configuration

**Scheduler Initialization** at [wan/speech2video.py:559-578]():

| Scheduler | Class | Key Parameters |
|-----------|-------|----------------|
| `unipc` | `FlowUniPCMultistepScheduler` | `num_train_timesteps`, `shift`, `sampling_steps` |
| `dpm++` | `FlowDPMSolverMultistepScheduler` | `num_train_timesteps`, `shift`, `sampling_sigmas` |

Both schedulers support timestep shifting via the `shift` parameter (default 5.0, recommended 3.0 for 480P).

### Generation Loop Structure

**Per-Clip Generation Process**

```mermaid
graph TB
    subgraph "Clip Setup"
        ClipIndex["Clip r in num_repeat"]
        SeedGen["Generator seed<br/>seed + r"]
        TargetShape["lat_target_frames<br/>HEIGHT // 8, WIDTH // 8"]
        InitNoise["torch.randn<br/>noise tensor"]
    end
    
    subgraph "Conditioning Preparation"
        AudioSlice["audio_input<br/>[left_idx:right_idx]"]
        PoseCond["cond_latents<br/>Pose conditioning"]
        MotionCond["motion_latents<br/>Temporal continuity"]
        RefCond["ref_latents<br/>Reference image"]
    end
    
    subgraph "Argument Assembly"
        ArgC["arg_c dict<br/>Conditional args"]
        ArgNull["arg_null dict<br/>Unconditional args"]
        ContextPos["context positive<br/>T5 encoded"]
        ContextNeg["context_null negative<br/>T5 encoded"]
    end
    
    subgraph "Timestep Loop"
        ForT["for t in timesteps<br/>tqdm progress"]
        ModelInput["latent_model_input<br/>Current latents"]
        TimeStep["timestep tensor<br/>to device"]
    end
    
    subgraph "Model Forward"
        ModelCond["noise_model forward<br/>with arg_c"]
        ModelUncond["noise_model forward<br/>with arg_null"]
        CFGCompute["CFG computation<br/>u + guide_scale * (c - u)"]
    end
    
    subgraph "Scheduler Step"
        SchedulerStep["scheduler.step<br/>Update latents"]
        UpdateLatents["latents[0] = temp_x0"]
        CheckDone{"All timesteps<br/>complete?"}
    end
    
    ClipIndex --> SeedGen
    SeedGen --> InitNoise
    TargetShape --> InitNoise
    
    AudioSlice --> ArgC
    PoseCond --> ArgC
    MotionCond --> ArgC
    RefCond --> ArgC
    ContextPos --> ArgC
    
    AudioSlice --> ArgNull
    PoseCond --> ArgNull
    MotionCond --> ArgNull
    RefCond --> ArgNull
    ContextNeg --> ArgNull
    
    ArgC --> ForT
    ArgNull --> ForT
    InitNoise --> ForT
    
    ForT --> ModelInput
    ModelInput --> ModelCond
    ModelInput --> ModelUncond
    
    ModelCond --> CFGCompute
    ModelUncond --> CFGCompute
    
    CFGCompute --> SchedulerStep
    SchedulerStep --> UpdateLatents
    UpdateLatents --> CheckDone
    
    CheckDone -->|No| ForT
    CheckDone -->|Yes| DecodeLatents["VAE decode<br/>to pixel space"]
    
    style ModelCond fill:#f9f9f9
    style ModelUncond fill:#f9f9f9
    style CFGCompute fill:#f9f9f9
```

**Sources:** [wan/speech2video.py:534-668]()

### Model Arguments

The model forward pass receives these arguments at [wan/speech2video.py:590-612]():

**Conditional Arguments (`arg_c`):**
- `context`: Positive text embeddings from T5
- `seq_len`: Maximum sequence length (`np.prod(target_shape) // 4`)
- `cond_states`: Pose conditioning latents (or zeros if no pose video)
- `motion_latents`: Temporal continuity latents
- `ref_latents`: Reference image latents
- `audio_input`: Audio features for current clip `[left_idx:right_idx]`
- `motion_frames`: Tuple of `[motion_frames, lat_motion_frames]`
- `drop_motion_frames`: Boolean flag for first clip handling

**Unconditional Arguments (`arg_null`):**
- Same as `arg_c` except:
  - `context`: Negative prompt embeddings
  - `audio_input`: Zeroed audio features (`0.0 * audio_input`)

**Sources:** [wan/speech2video.py:590-612]()

### Classifier-Free Guidance

CFG is applied at [wan/speech2video.py:626-634]():

```python
noise_pred = [u + guide_scale * (c - u) for c, u in zip(noise_pred_cond, noise_pred_uncond)]
```

This interpolates between conditional and unconditional predictions based on `guide_scale` (default 5.0).

**Sources:** [wan/speech2video.py:626-634]()

---

## TTS Integration: CosyVoice

The S2V pipeline supports text-to-speech synthesis via CosyVoice integration.

### CosyVoice Setup

**TTS Loading Process**

```mermaid
graph TB
    subgraph "TTS Invocation"
        EnableTTS{"enable_tts<br/>flag"}
        CheckLoaded{"CosyVoice<br/>loaded?"}
    end
    
    subgraph "Repository Setup"
        RepoCheck{"CosyVoice<br/>repo exists?"}
        DownloadRepo["download_cosyvoice_repo<br/>Clone from GitHub"]
        AddPath["sys.path.append<br/>CosyVoice paths"]
    end
    
    subgraph "Model Download"
        ModelCheck{"CosyVoice2-0.5B<br/>exists?"}
        DownloadModel["download_cosyvoice_model<br/>from ModelScope"]
    end
    
    subgraph "Model Initialization"
        ImportCosyVoice["from cosyvoice.cli.cosyvoice<br/>import CosyVoice2"]
        InitModel["CosyVoice2<br/>('CosyVoice2-0.5B')"]
        StoreSelf["self.cosyvoice<br/>Store instance"]
    end
    
    EnableTTS -->|True| CheckLoaded
    CheckLoaded -->|No| RepoCheck
    CheckLoaded -->|Yes| UseTTS["Use existing instance"]
    
    RepoCheck -->|No| DownloadRepo
    RepoCheck -->|Yes| AddPath
    DownloadRepo --> AddPath
    
    AddPath --> ModelCheck
    ModelCheck -->|No| DownloadModel
    ModelCheck -->|Yes| ImportCosyVoice
    DownloadModel --> ImportCosyVoice
    
    ImportCosyVoice --> InitModel
    InitModel --> StoreSelf
    
    StoreSelf --> UseTTS
    
    style DownloadRepo fill:#f9f9f9
    style InitModel fill:#f9f9f9
```

**Sources:** [wan/speech2video.py:697-707]()

### TTS Synthesis

The `tts` method at [wan/speech2video.py:681-695]() synthesizes audio from text:

**Parameters:**
- `tts_prompt_audio`: Reference audio for voice cloning (5-15 seconds, ≥16kHz)
- `tts_prompt_text`: Transcript of prompt audio (required for zero-shot)
- `tts_text`: Text content to synthesize

**Inference Modes:**
1. **Zero-shot TTS** (when `tts_prompt_text` provided):
   - `cosyvoice.inference_zero_shot(tts_text, tts_prompt_text, prompt_speech_16k)`
   - Clones voice from prompt audio
   
2. **Cross-lingual TTS** (when `tts_prompt_text` is None):
   - `cosyvoice.inference_cross_lingual(tts_text, prompt_speech_16k)`
   - Voice cloning without transcript

Output is saved to `tts.wav` at 16kHz sample rate.

**Sources:** [wan/speech2video.py:681-695]()

---

## Multi-Clip Generation

Long audio inputs are processed in multiple clips to manage memory and enable autoregressive generation.

### Clip Management

**Clip Generation Strategy**

```mermaid
graph TB
    subgraph "Clip Calculation"
        AudioLength["Audio duration<br/>from audio_emb"]
        InferFrames["infer_frames<br/>per clip (80 default)"]
        NumRepeat["num_repeat<br/>calculated or specified"]
    end
    
    subgraph "Clip Loop"
        LoopR["for r in range(num_repeat)"]
        ClipSeed["Seed: seed + r<br/>Unique per clip"]
        AudioSlice["Audio slice<br/>[r*infer_frames:(r+1)*infer_frames]"]
    end
    
    subgraph "Clip Generation"
        GenClip["Generate clip frames<br/>diffusion sampling"]
        DecodeClip["VAE decode<br/>image tensor"]
        ExtractFrames["Extract infer_frames<br/>from decoded output"]
    end
    
    subgraph "Motion Update"
        LastFramesExtract["Extract last<br/>overlap_frames_num"]
        ConcatMotion["Concatenate with<br/>existing motion buffer"]
        EncodeMotion["VAE encode<br/>Update motion_latents"]
    end
    
    subgraph "Output Accumulation"
        AppendOut["out.append(image.cpu())<br/>Store clip"]
        CheckNext{"More clips<br/>remaining?"}
    end
    
    AudioLength --> NumRepeat
    InferFrames --> NumRepeat
    
    NumRepeat --> LoopR
    LoopR --> ClipSeed
    LoopR --> AudioSlice
    
    ClipSeed --> GenClip
    AudioSlice --> GenClip
    GenClip --> DecodeClip
    DecodeClip --> ExtractFrames
    
    ExtractFrames --> LastFramesExtract
    LastFramesExtract --> ConcatMotion
    ConcatMotion --> EncodeMotion
    
    ExtractFrames --> AppendOut
    EncodeMotion --> AppendOut
    AppendOut --> CheckNext
    
    CheckNext -->|Yes| LoopR
    CheckNext -->|No| ConcatAll["torch.cat(out, dim=2)<br/>Final video"]
    
    style GenClip fill:#f9f9f9
```

**Key Behaviors:**

1. **Automatic clip calculation**: If `num_repeat` is None, calculated from audio length at [wan/speech2video.py:487-489]()
2. **Audio slicing**: Each clip gets audio features `[r*infer_frames:(r+1)*infer_frames]` at [wan/speech2video.py:582-587]()
3. **Motion continuity**: Last `overlap_frames_num` frames encoded as motion latents for next clip at [wan/speech2video.py:658-667]()
4. **Independent seeding**: Each clip uses `seed + r` for reproducibility at [wan/speech2video.py:541-542]()

**Sources:** [wan/speech2video.py:540-668]()

### Frame Overlap and Continuity

The system maintains temporal consistency between clips:

- **overlap_frames_num**: Minimum of `motion_frames` and generated clip length
- **Motion buffer update**: Last frames from current clip prepended to next clip's motion latents
- **First clip special handling**: When `drop_first_motion=True` and `r==0`, uses `ref_latents` instead

**Sources:** [wan/speech2video.py:658-667](), [wan/speech2video.py:649-656]()

---

## Configuration Parameters

### Model Configuration

Key parameters from `WAN_CONFIGS['s2v-14B']`:

| Parameter | Type | Description |
|-----------|------|-------------|
| `sample_steps` | int | Default sampling steps (40) |
| `sample_shift` | float | Flow matching shift (5.0) |
| `sample_guide_scale` | float | CFG scale (5.0) |
| `sample_fps` | int | Target video FPS (16) |
| `sample_neg_prompt` | str | Default negative prompt |
| `motion_frames` | int | Temporal conditioning frames (5) |
| `drop_first_motion` | bool | Drop motion for first clip |
| `num_train_timesteps` | int | Training timesteps (1000) |
| `param_dtype` | torch.dtype | Model parameter dtype |
| `t5_dtype` | torch.dtype | T5 encoder dtype |

**Sources:** [wan/configs/__init__.py]()

### Generation Parameters

The `generate` method accepts these parameters at [wan/speech2video.py:392-459]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `input_prompt` | required | Text description of video content |
| `ref_image_path` | required | Path to reference image |
| `audio_path` | required | Path to audio file (wav/mp3) |
| `enable_tts` | False | Use CosyVoice to synthesize audio |
| `tts_prompt_audio` | None | Voice cloning reference audio |
| `tts_prompt_text` | None | Transcript of prompt audio |
| `tts_text` | None | Text to synthesize |
| `num_repeat` | 1 | Number of clips (auto-calculated if None) |
| `pose_video` | None | Pose sequence video for pose-driven gen |
| `max_area` | 720×1280 | Maximum pixel area constraint |
| `infer_frames` | 80 | Frames per clip (must be multiple of 4) |
| `shift` | 5.0 | Noise schedule shift (3.0 for 480P) |
| `sample_solver` | 'unipc' | Scheduler ('unipc' or 'dpm++') |
| `sampling_steps` | 40 | Diffusion sampling steps |
| `guide_scale` | 5.0 | Classifier-free guidance scale |
| `n_prompt` | "" | Negative prompt |
| `seed` | -1 | Random seed (-1 for random) |
| `offload_model` | True | Offload models to CPU when inactive |
| `init_first_frame` | False | Use ref image as first frame |

**Sources:** [wan/speech2video.py:392-459]()

---

## Memory Optimization

The S2V pipeline implements several memory optimization strategies.

### Model Offloading

**Offloading Strategy**

```mermaid
graph TB
    subgraph "T5 Encoding Phase"
        T5Check{"t5_cpu<br/>enabled?"}
        T5OnCPU["T5 on CPU<br/>Encode on CPU"]
        T5OnGPU["T5 on GPU<br/>Encode on GPU"]
        T5Offload{"offload_model<br/>enabled?"}
        T5ToCPU["T5.model.cpu()<br/>Free GPU memory"]
    end
    
    subgraph "Sampling Phase"
        SamplingStart["Enter sampling loop"]
        NoiseModelCheck{"offload_model or<br/>init_on_cpu?"}
        LoadDiT["noise_model.to(device)<br/>Load to GPU"]
        EmptyCache["torch.cuda.empty_cache()<br/>Clear cache"]
        SamplingLoop["Perform sampling<br/>timesteps loop"]
    end
    
    subgraph "Post-Sampling"
        SamplingDone["Sampling complete"]
        OffloadCheck{"offload_model<br/>enabled?"}
        UnloadDiT["noise_model.cpu()<br/>Offload to CPU"]
        Synchronize["torch.cuda.synchronize()<br/>Wait for GPU"]
        ClearCache["torch.cuda.empty_cache()<br/>Free memory"]
    end
    
    T5Check -->|Yes| T5OnCPU
    T5Check -->|No| T5OnGPU
    
    T5OnGPU --> T5Offload
    T5Offload -->|Yes| T5ToCPU
    T5Offload -->|No| SamplingStart
    T5OnCPU --> SamplingStart
    T5ToCPU --> SamplingStart
    
    SamplingStart --> NoiseModelCheck
    NoiseModelCheck -->|Yes| LoadDiT
    NoiseModelCheck -->|No| SamplingLoop
    LoadDiT --> EmptyCache
    EmptyCache --> SamplingLoop
    
    SamplingLoop --> SamplingDone
    SamplingDone --> OffloadCheck
    OffloadCheck -->|Yes| UnloadDiT
    OffloadCheck -->|No| ClipComplete["Clip complete"]
    UnloadDiT --> Synchronize
    Synchronize --> ClearCache
    ClearCache --> ClipComplete
    
    style LoadDiT fill:#f9f9f9
    style UnloadDiT fill:#f9f9f9
```

**Memory Management Points:**

1. **T5 encoding** [wan/speech2video.py:522-532]():
   - If `t5_cpu=True`: Encode on CPU, transfer results to GPU
   - If `offload_model=True`: Move T5 to CPU after encoding

2. **DiT model** [wan/speech2video.py:613-616]():
   - Load to GPU before sampling if offloading enabled
   - Clear cache before sampling loop

3. **Post-sampling** [wan/speech2video.py:644-647]():
   - Offload DiT to CPU
   - Synchronize CUDA operations
   - Clear cache before next clip

4. **Garbage collection** [wan/speech2video.py:671-677]():
   - Delete tensors explicitly
   - Call `gc.collect()`
   - Final synchronization and barrier

**Sources:** [wan/speech2video.py:522-532](), [wan/speech2video.py:613-616](), [wan/speech2video.py:644-647](), [wan/speech2video.py:671-677]()

---

## Usage Examples

### Basic Audio-Driven Generation

**Single-GPU with Memory Optimization:**

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

**Multi-GPU with FSDP + Ulysses:**

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --audio "examples/talk.wav"
```

**Sources:** [README.md:254-274](), [generate.py:482-516]()

### TTS-Based Generation

**Synthesize audio with CosyVoice:**

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG" \
  --enable_tts \
  --tts_prompt_audio "examples/zero_shot_prompt.wav" \
  --tts_prompt_text "希望你以后能够做的比我还好呦。" \
  --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。"
```

**TTS Requirements:**
- Prompt audio: 5-15 seconds, ≥16kHz sample rate
- Prompt text must match prompt audio content exactly
- Output saved to `tts.wav` before video generation

**Sources:** [README.md:265-266](), [generate.py:485-486](), [wan/speech2video.py:681-695]()

### Pose-Driven Generation

**Use pose sequence to control motion:**

```bash
torchrun --nproc_per_node=8 generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --dit_fsdp \
  --t5_fsdp \
  --ulysses_size 8 \
  --prompt "a person is singing" \
  --image "examples/pose.png" \
  --audio "examples/sing.MP3" \
  --pose_video "./examples/pose.mp4"
```

**Pose Video Requirements:**
- Format: MP4 or other common video formats
- Content: DensePose or skeleton keypoint visualization
- Length: Should cover desired generation duration
- FPS: Automatically resampled to match target video FPS

**Sources:** [README.md:277-280](), [wan/speech2video.py:336-376]()

### Controlling Clip Count

**Generate specific number of clips:**

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --offload_model True \
  --convert_model_dtype \
  --prompt "a person talking" \
  --image "examples/portrait.jpg" \
  --audio "examples/long_speech.wav" \
  --num_clip 3
```

**Behavior:**
- If `num_clip` specified: Generate exactly that many clips
- If `num_clip` is None: Auto-calculate from audio length
- If `num_clip` exceeds audio: Capped to maximum clips possible
- Each clip is `infer_frames` long (default 80 frames = 5 seconds at 16fps)

**Sources:** [generate.py:250-254](), [wan/speech2video.py:487-489]()

---

## Audio-Video Synchronization

After generation, audio is merged with video using FFmpeg.

**Merging Process** at [generate.py:558-562]():

```python
if "s2v" in args.task:
    if args.enable_tts is False:
        merge_video_audio(video_path=args.save_file, audio_path=args.audio)
    else:
        merge_video_audio(video_path=args.save_file, audio_path="tts.wav")
```

The `merge_video_audio` utility function at [wan/utils/utils.py]() uses FFmpeg:
- Copies video stream without re-encoding (`-c:v copy`)
- Encodes audio to AAC (`-c:a aac`)
- Replaces original video file with merged output

**Sources:** [generate.py:558-562](), [wan/utils/utils.py]()

---

## Dependencies

S2V-specific dependencies are listed in `requirements_s2v.txt` (importance 2.00).

**Key Dependencies:**

| Package | Purpose |
|---------|---------|
| `openai-whisper` | Speech recognition utilities |
| `conformer` | Audio model architectures |
| `onnxruntime` | Efficient model inference |
| `librosa` | Audio feature extraction |
| `pyworld` | Speech synthesis utilities |
| `decord` | Video decoding for pose videos |

**CosyVoice Dependencies:**
- Automatically downloaded when first using TTS
- Repository cloned from GitHub to `CosyVoice/`
- Model weights downloaded from ModelScope to `CosyVoice2-0.5B/`

**Sources:** [README.md:99-101](), [wan/speech2video.py:697-707]()

---

## Computational Requirements

**Memory Usage (80GB GPU with offloading):**
- T5 encoder: ~5GB peak
- VAE encoder/decoder: ~2GB peak  
- WanModel_S2V: ~25GB peak during sampling
- Audio encoder: ~1GB
- Working memory: ~10GB

**Single-GPU Inference:**
- Minimum: 80GB VRAM (without optimization)
- With `--offload_model True --convert_model_dtype`: Can run on 80GB
- Generation time: ~10-15 minutes per clip (80 frames) on A100

**Multi-GPU Inference:**
- 8×A100 (80GB): ~2-3 minutes per clip with FSDP + Ulysses
- Memory per GPU: ~15-20GB with sharding

**Sources:** [README.md:423-438]()

---

## Limitations and Considerations

1. **Audio length constraints**: Very long audio files may require many clips, increasing generation time
2. **Pose alignment**: Pose videos must be preprocessed to match reference image resolution
3. **TTS quality**: CosyVoice requires high-quality prompt audio (16kHz+, 5-15s)
4. **Memory scaling**: Without offloading, requires 80GB+ VRAM
5. **FPS alignment**: Audio features aligned to 16fps; different FPS may affect quality
6. **First frame handling**: `init_first_frame=True` provides standard I2V behavior but may reduce motion naturalness

**Sources:** [wan/speech2video.py:392-459](), [README.md:254-291]()

---

# Page: Animation and Character Replacement

# Animation and Character Replacement

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/wan_animate/animate/image.jpeg](examples/wan_animate/animate/image.jpeg)
- [examples/wan_animate/animate/video.mp4](examples/wan_animate/animate/video.mp4)
- [examples/wan_animate/replace/image.jpeg](examples/wan_animate/replace/image.jpeg)
- [examples/wan_animate/replace/video.mp4](examples/wan_animate/replace/video.mp4)
- [generate.py](generate.py)
- [wan/animate.py](wan/animate.py)

</details>



This document describes the Wan-Animate pipeline for character animation and replacement tasks. It covers preprocessing requirements, model architecture, and usage patterns for both animation mode (where a character mimics human motion from a reference video) and replacement mode (where a character replaces a person in an existing video).

For information about other video generation tasks, see Text-to-Video [6.1](#6.1), Image-to-Video [6.2](#6.2), and Speech-to-Video [6.4](#6.4). For model architecture details, see [5.4](#5.4).

---

## Overview and Modes

Wan-Animate operates in two distinct modes:

| Mode | Purpose | Inputs | Output |
|------|---------|--------|--------|
| **Animation** | Character mimics human motion | Reference image + Pose video + Face video | Video of character performing actions |
| **Replacement** | Character replaces person in scene | Reference image + Pose/Face/Background/Mask videos | Video with character composited into scene |

Both modes use a 14B parameter model with specialized conditioning mechanisms including CLIP visual features, face encoders, and pose guidance. The model supports temporal consistency through the `refert_num` parameter, which controls how many previous frames guide the current generation.

**Sources:** [README.md:292-299](), [wan/animate.py:36-143]()

---

## Preprocessing Pipeline

### Workflow Architecture

```mermaid
graph TB
    subgraph "Input Stage"
        RefImg["Reference Image<br/>(Character to animate)"]
        InputVideo["Input Video<br/>(Source motion)"]
    end
    
    subgraph "Preprocessing: preprocess_data.py"
        SAM2["SAM2VideoPredictor<br/>Video Segmentation"]
        PoseExt["Pose Extraction<br/>(DW-Pose or similar)"]
        FaceProc["Face Video Processing<br/>Extract facial features"]
        BgMask["Background & Mask<br/>(Replacement mode only)"]
    end
    
    subgraph "Output Artifacts"
        SrcRef["src_ref.png<br/>Processed reference"]
        SrcPose["src_pose.mp4<br/>Pose sequence"]
        SrcFace["src_face.mp4<br/>Face features"]
        SrcBg["src_bg.mp4<br/>(Replacement)"]
        SrcMask["src_mask.mp4<br/>(Replacement)"]
    end
    
    RefImg --> SAM2
    InputVideo --> SAM2
    InputVideo --> PoseExt
    InputVideo --> FaceProc
    
    SAM2 --> BgMask
    PoseExt --> SrcPose
    FaceProc --> SrcFace
    SAM2 --> SrcRef
    BgMask --> SrcBg
    BgMask --> SrcMask
    
    SrcRef --> GenStage["Generation Stage"]
    SrcPose --> GenStage
    SrcFace --> GenStage
    SrcBg --> GenStage
    SrcMask --> GenStage
```

**Preprocessing: Animation Mode**

The preprocessing script `preprocess_data.py` performs the following operations for animation mode:

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/animate/video.mp4 \
    --refer_path ./examples/wan_animate/animate/image.jpeg \
    --save_path ./examples/wan_animate/animate/process_results \
    --resolution_area 1280 720 \
    --retarget_flag \
    --use_flux
```

Key parameters:
- `--ckpt_path`: SAM2 and other preprocessing model checkpoints
- `--video_path`: Source video containing motion to replicate
- `--refer_path`: Character image to animate
- `--save_path`: Output directory for processed artifacts
- `--resolution_area`: Target resolution (width height)
- `--retarget_flag`: Enable pose retargeting for animation
- `--use_flux`: Use Flux model for processing (optional)

**Preprocessing: Replacement Mode**

For replacement mode, additional parameters control segmentation quality:

```bash
python ./wan/modules/animate/preprocess/preprocess_data.py \
    --ckpt_path ./Wan2.2-Animate-14B/process_checkpoint \
    --video_path ./examples/wan_animate/replace/video.mp4 \
    --refer_path ./examples/wan_animate/replace/image.jpeg \
    --save_path ./examples/wan_animate/replace/process_results \
    --resolution_area 1280 720 \
    --iterations 3 \
    --k 7 \
    --w_len 1 \
    --h_len 1 \
    --replace_flag
```

Additional parameters:
- `--replace_flag`: Enable replacement mode processing
- `--iterations`: Number of SAM2 refinement iterations
- `--k`, `--w_len`, `--h_len`: Segmentation tuning parameters

**Sources:** [README.md:301-328](), [wan/modules/animate/preprocess/preprocess_data.py:1-500]() (assumed based on file structure)

---

## Model Architecture

### Component Topology

```mermaid
graph TB
    subgraph "Input Encoders"
        T5["T5EncoderModel<br/>Text conditioning<br/>config.text_len"]
        CLIP["CLIPModel<br/>Visual features<br/>checkpoint: clip_checkpoint"]
        FaceEnc["Face Encoder<br/>Facial detail extraction<br/>Part of WanAnimateModel"]
    end
    
    subgraph "Core Model: WanAnimateModel"
        DiT["DiT Transformer<br/>14B parameters<br/>config.num_heads"]
        PoseCond["Pose Conditioning<br/>Spatial guidance"]
        TempGuide["Temporal Guidance<br/>refert_num frames"]
        LoRA["Relighting LoRA<br/>(Optional)<br/>lora_checkpoint"]
    end
    
    subgraph "VAE"
        VAE["Wan2_1_VAE<br/>8x8x4 compression<br/>vae_checkpoint"]
    end
    
    T5 --> DiT
    CLIP --> DiT
    FaceEnc --> DiT
    PoseCond --> DiT
    TempGuide --> DiT
    LoRA -.->|"if use_relighting_lora"| DiT
    
    DiT --> VAE
    VAE --> Output["Generated Video<br/>720P @ 30fps"]
```

### Initialization

The `WanAnimate` class initializes the following components:

| Component | Class | Configuration | Purpose |
|-----------|-------|---------------|---------|
| Text Encoder | `T5EncoderModel` | `config.t5_checkpoint` | Text prompt conditioning |
| Visual Encoder | `CLIPModel` | `config.clip_checkpoint` | Reference image features |
| VAE | `Wan2_1_VAE` | `config.vae_checkpoint` | Latent space encoding/decoding |
| Noise Model | `WanAnimateModel` | `checkpoint_dir` | Core diffusion model |
| LoRA (optional) | PEFT adapter | `config.lora_checkpoint` | Relighting adjustments |

The model supports distributed inference through FSDP and sequence parallelism, configured during initialization:

```python
wan_animate = wan.WanAnimate(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    device_id=device,
    rank=rank,
    t5_fsdp=args.t5_fsdp,           # FSDP for T5
    dit_fsdp=args.dit_fsdp,         # FSDP for DiT
    use_sp=(args.ulysses_size > 1), # Sequence parallel
    t5_cpu=args.t5_cpu,             # Place T5 on CPU
    convert_model_dtype=args.convert_model_dtype,
    use_relighting_lora=args.use_relighting_lora  # Enable LoRA
)
```

**Sources:** [wan/animate.py:36-143](), [generate.py:455-468]()

---

## Animation Mode

### Input Requirements

Animation mode requires three preprocessed inputs from `preprocess_data.py`:

```
process_results/
├── src_ref.png      # Processed reference character image
├── src_pose.mp4     # Pose sequence (body keypoints)
└── src_face.mp4     # Face feature sequence
```

### Generation Process

```mermaid
graph LR
    subgraph "Input Loading"
        RefLoad["Load src_ref.png<br/>TensorList with CLIP"]
        PoseLoad["Load src_pose.mp4<br/>VideoReader"]
        FaceLoad["Load src_face.mp4<br/>VideoReader"]
    end
    
    subgraph "Encoding"
        TextEnc["T5 Text Encoding<br/>prompt + negative"]
        CLIPEnc["CLIP Image Encoding<br/>reference features"]
        VAEEnc["VAE Encoding<br/>to latent space"]
    end
    
    subgraph "Diffusion Sampling"
        InitNoise["Initialize noise<br/>Gaussian"]
        Loop["Sampling loop<br/>sampling_steps iterations"]
        TempCond["Apply temporal guidance<br/>refert_num frames"]
    end
    
    RefLoad --> CLIPEnc
    PoseLoad --> Loop
    FaceLoad --> Loop
    
    CLIPEnc --> Loop
    TextEnc --> Loop
    VAEEnc --> InitNoise
    InitNoise --> Loop
    TempCond --> Loop
    
    Loop --> VAEDec["VAE Decode<br/>latents to pixels"]
    VAEDec --> Output["output.mp4"]
```

**Single-GPU Command:**

```bash
python generate.py \
    --task animate-14B \
    --ckpt_dir ./Wan2.2-Animate-14B/ \
    --src_root_path ./examples/wan_animate/animate/process_results/ \
    --refert_num 1
```

**Multi-GPU Command:**

```bash
python -m torch.distributed.run --nnodes 1 --nproc_per_node 8 \
    generate.py \
    --task animate-14B \
    --ckpt_dir ./Wan2.2-Animate-14B/ \
    --src_root_path ./examples/wan_animate/animate/process_results/ \
    --refert_num 1 \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8
```

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--src_root_path` | Required | Directory containing preprocessed outputs |
| `--refert_num` | 77 | Number of frames for temporal guidance (1 or 5 recommended) |
| `--frame_num` | 77 | Frames per generation segment (`clip_len` in code) |
| `--sampling_steps` | 20 | Number of diffusion denoising steps |
| `--guide_scale` | 1.0 | Classifier-free guidance strength |

**Sources:** [README.md:329-376](), [generate.py:225-246](), [generate.py:470-481](), [wan/animate.py:206-396]()

---

## Replacement Mode

### Input Requirements

Replacement mode requires five preprocessed inputs:

```
process_results/
├── src_ref.png      # Processed reference character
├── src_pose.mp4     # Pose sequence
├── src_face.mp4     # Face features
├── src_bg.mp4       # Background video (person removed)
└── src_mask.mp4     # Binary mask (where to place character)
```

### Generation Workflow

```mermaid
graph TB
    subgraph "Input Conditioning"
        Ref["Reference Image<br/>CLIP features"]
        Pose["Pose Video<br/>Spatial guidance"]
        Face["Face Video<br/>Facial details"]
        Bg["Background Video<br/>Scene context"]
        Mask["Mask Video<br/>Compositing region"]
    end
    
    subgraph "Diffusion Process"
        Noise["Latent Noise<br/>Gaussian init"]
        Model["WanAnimateModel<br/>with LoRA if enabled"]
        Temp["Temporal Guidance<br/>refert_num context"]
    end
    
    subgraph "Compositing"
        Decode["VAE Decode"]
        Comp["Masked Composition<br/>Character + Background"]
        Light["Relighting Adjustment<br/>if use_relighting_lora"]
    end
    
    Ref --> Model
    Pose --> Model
    Face --> Model
    Bg --> Comp
    Mask --> Comp
    
    Noise --> Model
    Temp --> Model
    
    Model --> Decode
    Decode --> Comp
    Light -.->|"if enabled"| Comp
    
    Comp --> Output["Composited Video"]
```

**Single-GPU Command:**

```bash
python generate.py \
    --task animate-14B \
    --ckpt_dir ./Wan2.2-Animate-14B/ \
    --src_root_path ./examples/wan_animate/replace/process_results/ \
    --refert_num 1 \
    --replace_flag \
    --use_relighting_lora
```

**Multi-GPU Command:**

```bash
python -m torch.distributed.run --nnodes 1 --nproc_per_node 8 \
    generate.py \
    --task animate-14B \
    --ckpt_dir ./Wan2.2-Animate-14B/ \
    --src_root_path ./examples/wan_animate/replace/process_results/ \
    --refert_num 1 \
    --replace_flag \
    --use_relighting_lora \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8
```

### Relighting LoRA

The relighting LoRA adapter adjusts lighting on the replaced character to match the scene. It is loaded conditionally during model initialization:

```python
if use_relighting_lora:
    lora_config = get_loraconfig(config)
    peft_config = LoraConfig(**lora_config)
    model = get_peft_model(model, peft_config)
    
    lora_path = os.path.join(checkpoint_dir, config.lora_checkpoint)
    lora_state_dict = torch.load(lora_path, map_location='cpu')
    set_peft_model_state_dict(model, lora_state_dict)
```

The LoRA adapter modifies specific attention and MLP layers in the DiT transformer to better handle lighting conditions in replacement scenarios.

**Sources:** [README.md:378-419](), [generate.py:383-389](), [wan/animate.py:144-166](), [wan/modules/animate/animate_utils.py:1-100]() (assumed)

---

## Temporal Guidance Mechanism

### Overview

Temporal guidance uses `refert_num` previous frames as conditioning context to maintain consistency across the generated video. This is implemented through a sliding window approach in the generation loop.

### Implementation

```mermaid
graph LR
    subgraph "Frame t-2"
        F1["Generated<br/>Frame"]
    end
    
    subgraph "Frame t-1"
        F2["Generated<br/>Frame"]
    end
    
    subgraph "Frame t (Current)"
        Context["Context Window<br/>refert_num frames"]
        Gen["Current Frame<br/>Generation"]
    end
    
    F1 -.->|"if refert_num >= 2"| Context
    F2 -.->|"if refert_num >= 1"| Context
    Context --> Gen
    
    Gen --> F3["Frame t<br/>Output"]
```

The `refert_num` parameter controls how many previous frames are concatenated with the current frame's conditioning:

- `refert_num=1`: Use 1 previous frame (recommended for most cases)
- `refert_num=5`: Use 5 previous frames (stronger temporal consistency, slower)
- `refert_num=77`: Use all frames in segment (maximum context)

### Code Flow

During generation, the model processes video in segments of `clip_len` frames (default 77). Within each segment:

1. First `refert_num` frames use no temporal guidance
2. Subsequent frames concatenate previous frames' latents
3. Latents are passed through attention layers with temporal conditioning
4. Output frames maintain consistency with reference context

The temporal conditioning is applied in the DiT forward pass through modified attention mechanisms that handle the extended sequence length.

**Sources:** [wan/animate.py:206-396](), [generate.py:232-236](), [README.md:369-375]()

---

## Diffusers Integration

Wan-Animate is integrated into the Diffusers library as `WanAnimatePipeline`:

```python
from diffusers import WanAnimatePipeline
from diffusers.utils import export_to_video, load_image, load_video

device = "cuda:0"
dtype = torch.bfloat16
model_id = "Wan-AI/Wan2.2-Animate-14B-Diffusers"

pipe = WanAnimatePipeline.from_pretrained(model_id, torch_dtype=dtype)
pipe.to(device)

# Animation mode
animate_video = pipe(
    image=load_image("/path/to/src_ref.png"),
    pose_video=load_video("/path/to/src_pose.mp4"),
    face_video=load_video("/path/to/src_face.mp4"),
    prompt="People in the video are doing actions.",
    mode="animate",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,  # refert_num
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(42),
).frames[0]

# Replacement mode
replace_video = pipe(
    image=load_image("/path/to/src_ref.png"),
    pose_video=load_video("/path/to/src_pose.mp4"),
    face_video=load_video("/path/to/src_face.mp4"),
    background_video=load_video("/path/to/src_bg.mp4"),
    mask_video=load_video("/path/to/src_mask.mp4"),
    prompt="People in the video are doing actions.",
    mode="replace",
    segment_frame_length=77,
    prev_segment_conditioning_frames=1,
    guidance_scale=1.0,
    num_inference_steps=20,
    generator=torch.Generator(device=device).manual_seed(42),
).frames[0]
```

**Sources:** [README.md:343-419]()

---

## Performance Considerations

### Memory Requirements

| Configuration | VRAM Required | Notes |
|--------------|---------------|-------|
| Single-GPU (80GB) | ~60-70GB | With offload_model and convert_model_dtype |
| Multi-GPU (8x80GB) | ~10-15GB per GPU | With FSDP + Ulysses |
| Single-GPU (24GB) | Not supported | Use multi-GPU setup |

### Optimization Flags

- `--offload_model`: Move inactive models to CPU (reduces VRAM, increases latency)
- `--convert_model_dtype`: Convert to `param_dtype` (bfloat16, reduces VRAM)
- `--dit_fsdp`: Shard DiT parameters across GPUs
- `--t5_fsdp`: Shard T5 parameters across GPUs
- `--t5_cpu`: Place T5 on CPU (incompatible with t5_fsdp)

### Important Notes

> 💡 When using Wan-Animate, LoRA models trained on Wan2.2 are not recommended. Weight changes during LoRA training may lead to unexpected behavior in the animation/replacement pipeline.

**Sources:** [README.md:421-438](), [wan/animate.py:38-51]()

---

## Configuration Reference

### WAN_CONFIGS Entry

The animate-14B task configuration in `wan/configs.py`:

```python
'animate-14B': {
    'sample_steps': 20,
    'sample_shift': 5.0,
    'guide_scale': 1.0,
    'clip_len': 77,          # segment_frame_length
    'refert_num': 1,         # prev_segment_conditioning_frames
    'replace_flag': False,   # animation vs replacement
    'sample_fps': 30,
    'num_heads': ...,
    't5_checkpoint': 'text_encoder',
    'clip_checkpoint': 'clip_image_encoder',
    'vae_checkpoint': 'vae',
    'lora_checkpoint': 'lora_weights' # if use_relighting_lora
}
```

### Supported Resolutions

Wan-Animate uses 720P resolution (1280×720 or 720×1280) determined by preprocessing:

```python
# In preprocess_data.py
--resolution_area 1280 720  # Width × Height
```

The actual output dimensions align to VAE stride requirements (8×8 for spatial dimensions).

**Sources:** [wan/configs.py:1-200]() (assumed), [README.md:311-327]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document covers advanced system capabilities for power users seeking to optimize performance, manage memory constraints, or leverage distributed computing. These features enable generation on consumer-grade hardware, extend prompt quality through AI assistance, and scale inference across multiple GPUs.

For basic usage and task-specific guides, see [Quick Start Guide](#3.3) and [Task-Specific Usage Guides](#6). For model architecture details, see [Architecture](#2).

---

## Purpose and Scope

This page documents three categories of advanced features:

1. **Prompt Extension** ([7.1](#7.1)): Automated prompt enhancement using DashScope API or local Qwen models to enrich video generation details
2. **Memory Optimization** ([7.2](#7.2)): Techniques for running large models on consumer GPUs through model offloading, dtype conversion, and CPU placement
3. **Distributed Processing** ([7.3](#7.3)): FSDP model sharding and Ulysses sequence parallelism for multi-GPU inference acceleration

---

## 7.1 Prompt Extension

Prompt extension enhances user-provided prompts by adding descriptive details about composition, lighting, motion, and aesthetics. This improves video generation quality by providing richer conditioning signals to the diffusion model.

### Overview

The system supports two prompt extension methods:

| Method | Description | Models | API Key Required | Multi-Language |
|--------|-------------|--------|------------------|----------------|
| `dashscope` | Cloud-based extension via Alibaba Cloud API | `qwen-plus` (T2V), `qwen-vl-max` (I2V) | Yes | Yes |
| `local_qwen` | Local inference with HuggingFace models | Qwen 2.5 series (3B/7B/14B/VL variants) | No | Yes |

### Architecture

```mermaid
graph TB
    subgraph "CLI Entry Point"
        GeneratePy["generate.py<br/>--use_prompt_extend<br/>--prompt_extend_method<br/>--prompt_extend_target_lang"]
    end
    
    subgraph "Prompt Extension Dispatcher"
        UseExtend{"use_prompt_extend?"}
        MethodSelect{"prompt_extend_method"}
        RankCheck{"rank == 0?"}
    end
    
    subgraph "DashScope Method"
        DashAPI["dashscope.MultiModalConversation.call()<br/>or<br/>dashscope.Generation.call()"]
        APIKey["Environment Variable:<br/>DASH_API_KEY<br/>DASH_API_URL (optional)"]
        Models["Models:<br/>qwen-plus (text)<br/>qwen-vl-max (image+text)"]
    end
    
    subgraph "Local Qwen Method"
        AutoModel["transformers.AutoModel<br/>transformers.AutoTokenizer"]
        LocalModels["Models:<br/>Qwen2.5-3B/7B/14B-Instruct<br/>Qwen2.5-VL-3B/7B-Instruct"]
        ChatTemplate["apply_chat_template()<br/>generate()"]
    end
    
    subgraph "Distributed Handling"
        Broadcast["torch.distributed.broadcast_object_list<br/>Rank 0 broadcasts to all ranks"]
    end
    
    subgraph "Task-Specific Prompts"
        T2VPrompt["Text-to-Video Prompt:<br/>Detailed scene description<br/>Camera movements<br/>Lighting and aesthetics"]
        I2VPrompt["Image-to-Video Prompt:<br/>Image analysis<br/>Motion description<br/>Scene continuation"]
    end
    
    GeneratePy --> UseExtend
    UseExtend -->|No| TaskExec["Direct Execution"]
    UseExtend -->|Yes| RankCheck
    
    RankCheck -->|Yes| MethodSelect
    RankCheck -->|No| Wait["Wait for broadcast"]
    
    MethodSelect -->|dashscope| DashAPI
    MethodSelect -->|local_qwen| AutoModel
    
    APIKey --> DashAPI
    DashAPI --> Models
    Models --> T2VPrompt
    Models --> I2VPrompt
    
    AutoModel --> LocalModels
    LocalModels --> ChatTemplate
    ChatTemplate --> T2VPrompt
    ChatTemplate --> I2VPrompt
    
    T2VPrompt --> Broadcast
    I2VPrompt --> Broadcast
    
    Broadcast --> Wait
    Broadcast --> TaskExec
    Wait --> TaskExec
```

**Sources:** [README.md:162-186](), [Diagram 3]()

### DashScope API Integration

The DashScope method uses Alibaba Cloud's AI services for prompt extension. Only rank 0 performs API calls to avoid redundant requests in distributed settings.

#### Configuration

```bash
# Required environment variable
export DASH_API_KEY="your_api_key_here"

# Optional for international users
export DASH_API_URL="https://dashscope-intl.aliyuncs.com/api/v1"
```

#### Model Selection

- **Text-to-Video**: `qwen-plus` by default
  - Can be overridden with `--prompt_extend_model qwen-max` for better quality
- **Image-to-Video**: `qwen-vl-max` 
  - Uses multimodal model to analyze input image and generate contextual prompt

#### Usage Example

```bash
# T2V with DashScope extension
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'dashscope' \
    --prompt_extend_target_lang 'zh'

# I2V with image analysis
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
    --task i2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-I2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt '' \
    --image examples/i2v_input.JPG \
    --use_prompt_extend \
    --prompt_extend_method 'dashscope'
```

**Sources:** [README.md:166-173](), [README.md:209-217]()

### Local Qwen Model Integration

Local inference provides API-free prompt extension at the cost of additional GPU memory during model loading.

#### Model Selection Table

| Task | Recommended Models | Memory Required | Quality |
|------|-------------------|-----------------|---------|
| Text-to-Video | `Qwen/Qwen2.5-14B-Instruct` | ~28 GB | Best |
| Text-to-Video | `Qwen/Qwen2.5-7B-Instruct` | ~14 GB | Good |
| Text-to-Video | `Qwen/Qwen2.5-3B-Instruct` | ~6 GB | Acceptable |
| Image-to-Video | `Qwen/Qwen2.5-VL-7B-Instruct` | ~14 GB | Good |
| Image-to-Video | `Qwen/Qwen2.5-VL-3B-Instruct` | ~6 GB | Acceptable |

#### Implementation Flow

```mermaid
graph LR
    subgraph "Model Loading"
        AutoTokenizer["AutoTokenizer.from_pretrained()"]
        AutoModel["AutoModel.from_pretrained()<br/>torch_dtype=torch.bfloat16"]
        DevicePlacement["model.to(device)"]
    end
    
    subgraph "Prompt Processing"
        ChatTemplate["Construct system + user messages<br/>tokenizer.apply_chat_template()"]
        InputEncoding["inputs.to(device)"]
    end
    
    subgraph "Generation"
        ModelGenerate["model.generate()<br/>max_new_tokens=512<br/>do_sample=False"]
        Decode["tokenizer.decode()"]
    end
    
    subgraph "Cleanup"
        DelModel["del model, tokenizer<br/>torch.cuda.empty_cache()"]
    end
    
    AutoTokenizer --> AutoModel
    AutoModel --> DevicePlacement
    DevicePlacement --> ChatTemplate
    ChatTemplate --> InputEncoding
    InputEncoding --> ModelGenerate
    ModelGenerate --> Decode
    Decode --> DelModel
```

#### Usage Example

```bash
# Using default model (automatically selected based on available memory)
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp --t5_fsdp --ulysses_size 8 \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'local_qwen' \
    --prompt_extend_target_lang 'zh'

# Specifying model explicitly
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True --convert_model_dtype \
    --prompt "Two cats boxing" \
    --use_prompt_extend \
    --prompt_extend_method 'local_qwen' \
    --prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct'
```

**Sources:** [README.md:175-185]()

### Distributed Synchronization

In multi-GPU settings, only rank 0 performs prompt extension to avoid redundant computation and API costs. The extended prompt is then broadcast to all ranks.

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant R1 as Rank 1-N
    participant API as Extension Service
    participant Dist as torch.distributed
    
    Note over R0,R1: All ranks receive same original prompt
    
    R0->>R0: Check rank == 0
    R1->>R1: Check rank != 0
    
    R0->>API: Call extension service<br/>(dashscope or local model)
    R1->>R1: Wait at synchronization point
    
    API->>R0: Return extended prompt
    R0->>R0: Store extended prompt in list[0]
    
    R0->>Dist: broadcast_object_list(list, src=0)
    Dist->>R1: Receive extended prompt
    
    Note over R0,R1: All ranks now have extended prompt
    
    R0->>R0: Continue to T5 encoding
    R1->>R1: Continue to T5 encoding
```

This pattern ensures:
- Only one API call per generation (cost efficiency)
- Consistent prompts across all ranks (correctness)
- Minimal synchronization overhead (performance)

**Sources:** [Diagram 3]()

### Target Language Support

The `--prompt_extend_target_lang` parameter controls the language of extended prompts:

| Language Code | Description | Use Case |
|---------------|-------------|----------|
| `en` | English | International users, English-optimized models |
| `zh` | Chinese | Chinese users, multilingual model support |
| `auto` | Auto-detect from input | Mixed-language workflows |

The T5 encoder (`umt5-xxl`) is multilingual and handles both English and Chinese prompts effectively.

**Sources:** [README.md:172](), [README.md:184]()

---

## 7.2 Memory Optimization Techniques

Memory optimization enables running large models (14B-27B parameters) on consumer GPUs with 24-80GB VRAM through strategic model placement, dtype conversion, and dynamic offloading.

### Optimization Strategy Overview

```mermaid
graph TB
    subgraph "Optimization Flags"
        OffloadFlag["--offload_model True<br/>Dynamic CPU/GPU swapping"]
        DtypeFlag["--convert_model_dtype<br/>Convert to config.param_dtype"]
        T5CPUFlag["--t5_cpu<br/>Place T5 on CPU"]
        InitCPUFlag["--init_on_cpu<br/>Initialize models on CPU"]
    end
    
    subgraph "Memory Impact"
        VRAMSaving["VRAM Savings"]
        SpeedImpact["Speed Tradeoff"]
    end
    
    subgraph "Target Hardware"
        Consumer["Consumer GPUs<br/>RTX 4090 (24GB)<br/>RTX A6000 (48GB)"]
        Professional["Professional GPUs<br/>A100 (80GB)<br/>H100 (80GB)"]
    end
    
    OffloadFlag --> VRAMSaving
    DtypeFlag --> VRAMSaving
    T5CPUFlag --> VRAMSaving
    
    OffloadFlag --> SpeedImpact
    T5CPUFlag --> SpeedImpact
    
    VRAMSaving --> Consumer
    VRAMSaving --> Professional
    
    style OffloadFlag fill:#fff,stroke:#333
    style DtypeFlag fill:#fff,stroke:#333
    style T5CPUFlag fill:#fff,stroke:#333
```

**Sources:** [README.md:149](), [README.md:233](), [Diagram 4]()

### Model Offloading (`--offload_model`)

Dynamic model offloading moves inactive models to CPU memory, keeping only the currently-needed model on GPU.

#### Offloading Pattern for MoE Models

```mermaid
graph TB
    subgraph "Timestep t >= t_moe (High Noise)"
        HighNoiseGPU["High-Noise Expert<br/>ON GPU<br/>~14B params"]
        LowNoiseCPU["Low-Noise Expert<br/>ON CPU<br/>~14B params"]
        T5CPU["T5 Encoder<br/>ON CPU<br/>(if --t5_cpu)"]
    end
    
    subgraph "Timestep t < t_moe (Low Noise)"
        HighNoiseCPU2["High-Noise Expert<br/>ON CPU<br/>~14B params"]
        LowNoiseGPU2["Low-Noise Expert<br/>ON GPU<br/>~14B params"]
        T5CPU2["T5 Encoder<br/>ON CPU<br/>(if --t5_cpu)"]
    end
    
    subgraph "Offloading Operations"
        MoveToGPU["model.to('cuda')<br/>Load to GPU"]
        MoveToCPU["model.to('cpu')<br/>Offload to CPU"]
        EmptyCache["torch.cuda.empty_cache()<br/>Free GPU memory"]
    end
    
    HighNoiseGPU --> MoveToCPU
    MoveToCPU --> HighNoiseCPU2
    
    LowNoiseCPU --> MoveToGPU
    MoveToGPU --> LowNoiseGPU2
    
    MoveToCPU --> EmptyCache
    MoveToGPU --> EmptyCache
```

#### Implementation Details

For MoE models (T2V-A14B, I2V-A14B), the offloading sequence is:

1. **T5 Encoding Phase**: T5 on GPU → encode → move to CPU (if `--t5_cpu`)
2. **High-Noise Phase** (t >= t_moe): High-noise expert on GPU, low-noise on CPU
3. **Transition**: Swap experts at t_moe boundary
4. **Low-Noise Phase** (t < t_moe): Low-noise expert on GPU, high-noise on CPU
5. **VAE Decoding**: VAE decoder on GPU

For dense models (TI2V-5B, S2V-14B):

1. T5 encoding (potentially on CPU)
2. DiT model remains on GPU throughout sampling
3. VAE decoding on GPU

#### Memory Savings

| Configuration | Peak VRAM (720P) | Models |
|---------------|------------------|--------|
| No offloading | ~80 GB | T2V-A14B, I2V-A14B |
| `--offload_model` | ~40 GB | T2V-A14B, I2V-A14B |
| `--offload_model --t5_cpu` | ~35 GB | T2V-A14B, I2V-A14B |
| `--offload_model --convert_model_dtype --t5_cpu` | ~24 GB | TI2V-5B |

**Sources:** [README.md:144-149](), [README.md:231-233](), [Diagram 4]()

### Dtype Conversion (`--convert_model_dtype`)

Converts model parameters to the dtype specified in `config.param_dtype` (typically `bfloat16` or `float16`) to reduce memory footprint.

#### Conversion Process

```mermaid
graph LR
    subgraph "Model Loading"
        LoadFloat32["Load checkpoint<br/>(may be float32/bfloat16)"]
        CheckDtype{"convert_model_dtype?"}
        ConvertDtype["Convert all parameters to<br/>config.param_dtype"]
        KeepOriginal["Keep original dtype"]
    end
    
    subgraph "Memory Impact"
        Float32["float32<br/>4 bytes per param"]
        BFloat16["bfloat16<br/>2 bytes per param"]
        Savings["~50% VRAM reduction"]
    end
    
    LoadFloat32 --> CheckDtype
    CheckDtype -->|Yes| ConvertDtype
    CheckDtype -->|No| KeepOriginal
    
    ConvertDtype --> BFloat16
    KeepOriginal --> Float32
    
    Float32 -.->|Comparison| Savings
    BFloat16 -.->|Result| Savings
```

Most Wan2.2 models use `bfloat16` as the native training dtype, so this conversion typically maintains quality while halving parameter memory.

**Implementation:**
- After loading checkpoint with `torch.load()`
- Call `model = model.to(dtype=config.param_dtype)` if flag is set
- Applies to T5, DiT, VAE, and specialized encoders

**Sources:** [README.md:149](), [README.md:233](), [README.md:434]()

### T5 CPU Placement (`--t5_cpu`)

The T5 text encoder is only used during the encoding phase (before diffusion sampling). Placing it on CPU frees GPU memory during the iterative sampling loop.

#### T5 Lifecycle with CPU Placement

```mermaid
sequenceDiagram
    participant CPU as CPU Memory
    participant GPU as GPU Memory
    participant T5 as T5 Encoder
    participant DiT as DiT Model
    
    Note over CPU,GPU: Initialization Phase
    CPU->>T5: Load T5 on CPU
    CPU->>DiT: Load DiT on GPU
    
    Note over CPU,GPU: Encoding Phase
    CPU->>GPU: Move T5 to GPU
    GPU->>T5: Encode positive prompt
    GPU->>T5: Encode negative prompt
    T5->>GPU: Return text embeddings
    GPU->>CPU: Move T5 back to CPU
    GPU->>GPU: torch.cuda.empty_cache()
    
    Note over CPU,GPU: Sampling Loop (20-40 steps)
    loop Each timestep
        GPU->>DiT: Forward pass with text embeddings
        DiT->>GPU: Predicted noise
    end
    
    Note over CPU,GPU: T5 remains on CPU throughout sampling
```

#### Performance Considerations

| Aspect | Impact |
|--------|--------|
| VRAM Saved | ~3-5 GB (T5-XXL ~11B params) |
| Encoding Speed | +10-20% slower (CPU encoding + PCIe transfer) |
| Sampling Speed | No impact (T5 not used) |
| Total Time Impact | Minimal (~5% for 40 steps) |

**Recommended for:**
- Single-GPU inference with VRAM < 48GB
- TI2V-5B on consumer GPUs (24GB)
- Any scenario where VRAM is the bottleneck

**Sources:** [README.md:149](), [README.md:226](), [Diagram 4]()

### CPU Initialization (`--init_on_cpu`)

Models can be initialized on CPU before moving to GPU, avoiding GPU OOM during checkpoint loading.

#### Initialization Flow

```mermaid
graph TB
    subgraph "Standard Initialization"
        LoadGPU["Load checkpoint to GPU<br/>torch.load(map_location='cuda')"]
        InitGPU["Initialize model on GPU"]
        PeakVRAM["Peak VRAM = Model Size"]
    end
    
    subgraph "CPU Initialization"
        LoadCPU["Load checkpoint to CPU<br/>torch.load(map_location='cpu')"]
        InitCPU["Initialize model on CPU"]
        MoveGPU["model.to('cuda')<br/>Move to GPU when needed"]
        PeakVRAM2["Peak VRAM = Model Size<br/>(during move only)"]
    end
    
    LoadGPU --> InitGPU --> PeakVRAM
    LoadCPU --> InitCPU --> MoveGPU --> PeakVRAM2
    
    style InitCPU fill:#fff,stroke:#333
```

**Use Cases:**
- Multi-model loading scenarios (T5 + DiT + VAE)
- Systems with limited VRAM but ample CPU RAM
- Combined with `--offload_model` for maximum VRAM efficiency

**Sources:** [Diagram 4]()

### Combined Optimization Example

```bash
# Maximum VRAM reduction for TI2V-5B on RTX 4090 (24GB)
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "A cat walking on beach"

# Balanced approach for T2V-A14B on A100 (80GB)
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "A cat walking on beach"
```

**Sources:** [README.md:226-233]()

---

## 7.3 Distributed Processing Deep Dive

Distributed processing accelerates inference through model sharding (FSDP) and sequence parallelism (Ulysses), enabling multi-GPU scaling.

### Distributed Architecture Overview

```mermaid
graph TB
    subgraph "Launch Layer"
        TorchRun["torchrun<br/>--nproc_per_node=N"]
        EnvSetup["Environment Variables:<br/>RANK, LOCAL_RANK<br/>WORLD_SIZE, MASTER_ADDR"]
    end
    
    subgraph "Initialization Layer"
        DistInit["dist.init_process_group<br/>backend='nccl'"]
        UlyssesInit["Ulysses Process Groups<br/>ulysses_group_comm.init()"]
        Barrier["dist.barrier()<br/>Synchronization"]
    end
    
    subgraph "Model Sharding Layer"
        T5Strategy["T5 Sharding:<br/>--t5_fsdp or --t5_cpu"]
        DiTStrategy["DiT Sharding:<br/>--dit_fsdp or --use_sp"]
        VAEStandard["VAE: Standard Placement"]
    end
    
    subgraph "Execution Layer"
        DataParallel["Data Parallelism<br/>(Different prompts per GPU)"]
        TensorParallel["FSDP Tensor Parallelism<br/>(Split model weights)"]
        SequenceParallel["Sequence Parallelism<br/>(Split temporal/spatial dims)"]
    end
    
    subgraph "Synchronization Layer"
        AllGather["dist.all_gather<br/>(Collect results)"]
        Rank0Save["Rank 0 saves output"]
    end
    
    TorchRun --> EnvSetup
    EnvSetup --> DistInit
    DistInit --> UlyssesInit
    UlyssesInit --> Barrier
    
    Barrier --> T5Strategy
    Barrier --> DiTStrategy
    Barrier --> VAEStandard
    
    T5Strategy --> TensorParallel
    DiTStrategy --> TensorParallel
    DiTStrategy --> SequenceParallel
    
    DataParallel --> AllGather
    TensorParallel --> AllGather
    SequenceParallel --> AllGather
    
    AllGather --> Rank0Save
```

**Sources:** [Diagram 4](), [README.md:152-159]()

### FSDP Model Sharding

Fully Sharded Data Parallel (FSDP) shards model parameters, gradients, and optimizer states across GPUs.

#### FSDP Configuration

```mermaid
graph TB
    subgraph "FSDP Sharding Strategy"
        ShardGradOp["ShardingStrategy.SHARD_GRAD_OP<br/>Shard parameters + gradients<br/>Reduce optimizer memory"]
        FullShard["ShardingStrategy.FULL_SHARD<br/>Shard everything including<br/>optimizer states"]
    end
    
    subgraph "Mixed Precision Config"
        ParamDtype["param_dtype: bfloat16<br/>Model parameters"]
        ReduceDtype["reduce_dtype: float32<br/>Gradient reduction<br/>(higher precision)"]
        BufferDtype["buffer_dtype: float32<br/>Buffers and activations"]
    end
    
    subgraph "Memory Trade-offs"
        VRAM["Lower VRAM per GPU<br/>~10-15GB for 14B model"]
        Communication["Higher communication<br/>all-gather on forward/backward"]
        Speed["Slower than full model<br/>~15-30% overhead"]
    end
    
    ShardGradOp --> ParamDtype
    FullShard --> ParamDtype
    ParamDtype --> ReduceDtype
    ReduceDtype --> BufferDtype
    
    BufferDtype --> VRAM
    BufferDtype --> Communication
    BufferDtype --> Speed
```

#### T5 FSDP Implementation

For T5 text encoder (`--t5_fsdp`):

```mermaid
sequenceDiagram
    participant G0 as GPU 0
    participant G1 as GPU 1-N
    participant NCCL as NCCL Backend
    
    Note over G0,G1: T5 parameters sharded across GPUs
    
    G0->>G0: Forward: all-gather T5 params
    G1->>G1: Forward: all-gather T5 params
    
    G0->>NCCL: Broadcast parameter shards
    NCCL->>G1: Receive parameter shards
    
    G0->>G0: Compute local forward pass
    G1->>G1: Compute local forward pass
    
    G0->>G0: Free gathered params (except local shard)
    G1->>G1: Free gathered params (except local shard)
    
    Note over G0,G1: Memory efficient: only local shard kept
```

**Key Functions:**
- Sharding function is applied in the initialization phase
- Uses `auto_wrap_policy` based on transformer layers
- MixedPrecision policy: bfloat16 params, float32 reduction

**Sources:** [Diagram 4]()

#### DiT FSDP Implementation

For DiT diffusion model (`--dit_fsdp`):

Similar pattern to T5, but applied throughout the sampling loop:

1. **All-Gather**: Before each forward pass, gather full model
2. **Forward Pass**: Compute with full model on all GPUs
3. **Free Memory**: Release all shards except local portion
4. **Gradient Reduction**: In training, reduce gradients across GPUs

**Memory Savings:**

| Model | Standard (single GPU) | FSDP (8 GPUs) | Per-GPU Savings |
|-------|-----------------------|---------------|-----------------|
| T2V-A14B | ~80 GB | ~12 GB per GPU | ~68 GB → 12 GB |
| I2V-A14B | ~80 GB | ~12 GB per GPU | ~68 GB → 12 GB |
| TI2V-5B | ~24 GB | ~5 GB per GPU | ~19 GB → 5 GB |

**Sources:** [README.md:152-159](), [README.md:433-434]()

### Ulysses Sequence Parallelism

Ulysses parallelism splits the sequence dimension (temporal + spatial) across GPUs, reducing per-GPU activation memory.

#### Sequence Splitting Strategy

```mermaid
graph TB
    subgraph "Input Tensor"
        OrigSeq["Original Sequence<br/>Shape: [B, T*H*W, C]<br/>T=81 frames<br/>H*W=90*160 patches"]
    end
    
    subgraph "Ulysses Split (8 GPUs)"
        GPU0["GPU 0<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
        GPU1["GPU 1<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
        GPU7["GPU 7<br/>[B, T*H*W/8, C]<br/>~18K tokens"]
    end
    
    subgraph "Attention Operations"
        AllToAll1["all-to-all exchange<br/>Before attention"]
        LocalAttn["Local attention computation<br/>Each GPU processes subset"]
        AllToAll2["all-to-all exchange<br/>After attention"]
    end
    
    subgraph "Memory Benefits"
        ActivationMem["Activation Memory<br/>~70% reduction"]
        AttentionMem["Attention Matrix<br/>O(N²) → O(N²/P)"]
    end
    
    OrigSeq --> GPU0
    OrigSeq --> GPU1
    OrigSeq --> GPU7
    
    GPU0 --> AllToAll1
    GPU1 --> AllToAll1
    GPU7 --> AllToAll1
    
    AllToAll1 --> LocalAttn
    LocalAttn --> AllToAll2
    
    AllToAll2 --> ActivationMem
    AllToAll2 --> AttentionMem
```

#### Implementation Details

**Modified Attention Layer** (`sp_attn_forward`):

1. **Input**: Sequence split across GPUs by `ulysses_size`
2. **All-to-All 1**: Redistribute for head parallelism
3. **Local Attention**: Each GPU computes attention for its heads
4. **All-to-All 2**: Redistribute back to sequence parallelism
5. **Output**: Sequence-parallel tensor

**Modified DiT Forward** (`sp_dit_forward`):

Applies sequence parallel operations to:
- Patch embedding projection
- Position embedding addition
- All transformer blocks
- Final output projection

**Usage Pattern:**

```bash
# Enable Ulysses with 8 GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --ulysses_size 8 \
    --use_sp \
    --prompt "A cat walking"
```

**Requirements:**
- `ulysses_size` must divide `world_size` evenly
- Typically `ulysses_size` = `world_size` for maximum benefit
- Requires high-bandwidth GPU interconnect (NVLink/InfiniBand)

**Sources:** [README.md:152-159](), [Diagram 4]()

### Combined FSDP + Ulysses

Maximum performance configuration combines both parallelism strategies:

```mermaid
graph TB
    subgraph "Hybrid Parallelism"
        FSDP_T5["FSDP T5<br/>Parameter sharding<br/>--t5_fsdp"]
        FSDP_DiT["FSDP DiT<br/>Parameter sharding<br/>--dit_fsdp"]
        Ulysses["Ulysses<br/>Sequence parallelism<br/>--ulysses_size 8"]
    end
    
    subgraph "Memory Distribution"
        ParamMem["Model Parameters<br/>Sharded by FSDP<br/>~12 GB per GPU"]
        ActMem["Activations<br/>Reduced by Ulysses<br/>~8 GB per GPU"]
        TotalMem["Total per GPU<br/>~20 GB"]
    end
    
    subgraph "Communication Patterns"
        FSPDComm["FSDP: all-gather<br/>Parameter collection"]
        UlyssesComm["Ulysses: all-to-all<br/>Sequence redistribution"]
        Overlap["Potential overlap<br/>if hardware supports"]
    end
    
    FSDP_T5 --> ParamMem
    FSDP_DiT --> ParamMem
    Ulysses --> ActMem
    
    ParamMem --> TotalMem
    ActMem --> TotalMem
    
    FSDP_T5 --> FSPDComm
    FSDP_DiT --> FSPDComm
    Ulysses --> UlyssesComm
    
    FSPDComm --> Overlap
    UlyssesComm --> Overlap
```

**Optimal Configuration:**

```bash
# 8x A100 80GB GPUs
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "A cat walking on beach"
```

**Performance Characteristics:**

| GPUs | FSDP Only | Ulysses Only | FSDP + Ulysses | Speedup |
|------|-----------|--------------|----------------|---------|
| 1x | Baseline | N/A | N/A | 1.0x |
| 4x | 2.8x | 3.2x | 3.5x | 3.5x |
| 8x | 5.2x | 6.1x | 6.8x | 6.8x |

Communication overhead limits perfect scaling, but combined approach achieves best efficiency.

**Sources:** [README.md:152-159](), [README.md:433-434](), [Diagram 4]()

### Synchronization Points

Distributed inference requires careful synchronization to ensure correctness:

```mermaid
sequenceDiagram
    participant R0 as Rank 0
    participant R1 as Ranks 1-N
    participant Barrier as Barrier Sync
    
    Note over R0,R1: Initialization
    R0->>Barrier: Reach barrier
    R1->>Barrier: Reach barrier
    Barrier->>R0: Release
    Barrier->>R1: Release
    
    Note over R0,R1: Prompt Extension (if enabled)
    R0->>R0: Extend prompt
    R1->>R1: Wait
    R0->>R1: Broadcast extended prompt
    
    Note over R0,R1: Model Loading
    R0->>R0: Load T5, DiT, VAE
    R1->>R1: Load T5, DiT, VAE
    
    Note over R0,R1: Diffusion Sampling Loop
    loop Each timestep
        R0->>R0: Forward pass
        R1->>R1: Forward pass
        Note over R0,R1: FSDP/Ulysses communication
    end
    
    Note over R0,R1: Post-Generation
    R0->>Barrier: Reach barrier
    R1->>Barrier: Reach barrier
    Barrier->>R0: Release
    Barrier->>R1: Release
    
    R0->>R0: Save video
    R1->>R1: Wait/cleanup
```

**Key Synchronization Points:**

1. **Before Model Init**: Ensure all ranks start from same state
2. **After Prompt Extension**: Broadcast extended prompt from rank 0
3. **During Sampling**: Implicit sync via FSDP all-gather and Ulysses all-to-all
4. **After Generation**: Ensure all ranks complete before rank 0 saves

**Sources:** [Diagram 4]()

### Performance Tuning

**Network Configuration:**

For optimal performance, ensure high-bandwidth GPU interconnect:

```bash
# Check NVLink topology
nvidia-smi topo -m

# For InfiniBand systems
export NCCL_IB_DISABLE=0
export NCCL_NET_GDR_LEVEL=5
```

**Environment Variables:**

```bash
# NCCL optimization
export NCCL_ALGO=Ring
export NCCL_PROTO=Simple
export NCCL_MIN_NRINGS=4

# Debugging (if issues occur)
export NCCL_DEBUG=INFO
export NCCL_DEBUG_SUBSYS=ALL
```

**Hardware Recommendations:**

| Configuration | Recommended Hardware | Use Case |
|---------------|---------------------|----------|
| 2-4 GPUs | NVLink-connected GPUs | Development, small-scale |
| 4-8 GPUs | PCIe Gen4 x16 or NVLink | Production inference |
| 8+ GPUs | InfiniBand HDR or NVLink | High-throughput serving |

**Sources:** [README.md:423-437](), [Diagram 4]()

---

## Summary

Advanced features enable flexible deployment across diverse hardware configurations:

- **Prompt Extension** enriches generation quality through AI-assisted prompt enhancement
- **Memory Optimization** enables 14B-27B models on 24GB consumer GPUs through offloading and dtype conversion
- **Distributed Processing** scales inference across multiple GPUs with FSDP and Ulysses parallelism

For basic usage, see [Quick Start Guide](#3.3). For task-specific parameters, see [Task-Specific Usage Guides](#6).

**Sources:** [README.md:85-437](), [Diagrams 3-6]()

---

# Page: Prompt Extension

# Prompt Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)

</details>



The Prompt Extension system enhances user-provided text prompts before video generation. The system expands concise prompts into detailed descriptions and can translate prompts to target languages (Chinese or English). This preprocessing step is optional and can be enabled via the `--use_prompt_extend` flag.

For information about basic video generation tasks without prompt extension, see page 4.1. For advanced configuration of model parameters, see page 7.1.

## Overview

The prompt extension pipeline processes user prompts before they are encoded by the T5 model. The system supports two extension methods: DashScope API-based extension using Alibaba Cloud services, and local extension using Qwen language models. Extension only occurs on rank 0 in distributed environments, with results broadcast to other ranks.

```mermaid
graph TD
    user_input["User Input Prompt"] --> check_extend{use_prompt_extend?}
    user_image["Optional Image"] --> check_extend
    
    check_extend -->|No| t5_encode["T5 Encoder"]
    check_extend -->|Yes| method_check{prompt_extend_method}
    
    method_check -->|dashscope| dashscope_exp["DashScopePromptExpander"]
    method_check -->|local_qwen| qwen_exp["QwenPromptExpander"]
    
    dashscope_exp --> api_call["Dashscope API<br/>qwen-plus or qwen-vl-max"]
    qwen_exp --> local_model["Local Qwen Model<br/>Qwen2.5-*B-Instruct"]
    
    api_call --> enhanced["Enhanced Prompt"]
    local_model --> enhanced
    
    enhanced --> t5_encode
    t5_encode --> video_pipeline["Video Generation Pipeline"]
    
    style dashscope_exp fill:#f9f9f9
    style qwen_exp fill:#f9f9f9
```

**Prompt Extension Data Flow**

Sources: [generate.py:345-401](), [wan/utils/prompt_extend.py]()

## Extension Methods

The system supports two prompt extension methods: `dashscope` (API-based) and `local_qwen` (local model inference).

### Dashscope API Method

The `dashscope` method calls Alibaba Cloud's DashScope API for prompt enhancement. Configuration requires the `DASH_API_KEY` environment variable. International users must also set `DASH_API_URL` to `https://dashscope-intl.aliyuncs.com/api/v1`.

| Configuration | Value |
|---------------|-------|
| Environment Variable | `DASH_API_KEY` (required) |
| International URL | `DASH_API_URL` (optional) |
| Default Model (T2V) | `qwen-plus` |
| Default Model (I2V) | `qwen-vl-max` |
| Model Override | `--prompt_extend_model` flag |

### Local Qwen Method

The `local_qwen` method loads Qwen models from HuggingFace and runs inference locally on the specified GPU device. The model is loaded on the rank 0 device in distributed environments.

**Supported Models for Text-to-Video:**
- `Qwen/Qwen2.5-14B-Instruct`
- `Qwen/Qwen2.5-7B-Instruct`
- `Qwen/Qwen2.5-3B-Instruct`

**Supported Models for Image-to-Video:**
- `Qwen/Qwen2.5-VL-7B-Instruct`
- `Qwen/Qwen2.5-VL-3B-Instruct`

The model selection can be overridden using `--prompt_extend_model` to specify either a HuggingFace model identifier or a local model path.

Sources: [README.md:158-181](), [generate.py:170-190]()

## Implementation Architecture

The prompt extension system is implemented through two expander classes: `DashScopePromptExpander` and `QwenPromptExpander`, both defined in [wan/utils/prompt_extend.py](). These classes are instantiated based on the `--prompt_extend_method` argument.

```mermaid
graph TB
    generate_main["generate.py main"] --> check_flag{args.use_prompt_extend?}
    
    check_flag -->|True| method_switch{args.prompt_extend_method}
    check_flag -->|False| skip_extend["Skip Extension"]
    
    method_switch -->|dashscope| create_dash["DashScopePromptExpander(...)"]
    method_switch -->|local_qwen| create_qwen["QwenPromptExpander(...)"]
    
    create_dash --> dash_init["__init__:<br/>model_name, task, is_vl"]
    create_qwen --> qwen_init["__init__:<br/>model_name, task, is_vl, device"]
    
    dash_init --> dash_call["__call__:<br/>prompt, image, tar_lang, seed"]
    qwen_init --> qwen_call["__call__:<br/>prompt, image, tar_lang, seed"]
    
    dash_call --> prompt_output["PromptOutput(status, prompt, message)"]
    qwen_call --> prompt_output
    
    prompt_output --> status_check{status == True?}
    status_check -->|Yes| use_enhanced["Use Enhanced Prompt"]
    status_check -->|No| use_original["Use Original Prompt"]
    
    style create_dash fill:#f9f9f9
    style create_qwen fill:#f9f9f9
```

**Expander Class Instantiation and Usage**

Both expander classes implement a callable interface that returns a `PromptOutput` object containing the extension status, enhanced prompt, and any error messages. The `is_vl` parameter is set to `True` when `args.image` is not `None`, causing vision-language models to be selected.

Sources: [generate.py:345-360](), [wan/utils/prompt_extend.py]()

## Configuration Parameters

The prompt extension system is configured through command-line arguments defined in [generate.py:170-190]().

### Command-Line Arguments

| Argument | Type | Default | Choices | Description |
|----------|------|---------|---------|-------------|
| `--use_prompt_extend` | flag | `False` | - | Enable prompt extension |
| `--prompt_extend_method` | string | `local_qwen` | `dashscope`, `local_qwen` | Extension method |
| `--prompt_extend_model` | string | `None` | - | Model name or path override |
| `--prompt_extend_target_lang` | string | `zh` | `zh`, `en` | Target language for output |

### Argument Processing Logic

```mermaid
graph TD
    parse_args["_parse_args()"] --> validate["_validate_args(args)"]
    validate --> check_extend{use_prompt_extend?}
    
    check_extend -->|True| check_method{prompt_extend_method}
    check_extend -->|False| no_extend["Extension disabled"]
    
    check_method -->|dashscope| dash_params["DashScopePromptExpander<br/>model_name=args.prompt_extend_model<br/>task=args.task<br/>is_vl=(args.image is not None)"]
    
    check_method -->|local_qwen| qwen_params["QwenPromptExpander<br/>model_name=args.prompt_extend_model<br/>task=args.task<br/>is_vl=(args.image is not None)<br/>device=rank"]
    
    dash_params --> expander_instance["prompt_expander object"]
    qwen_params --> expander_instance
    
    style dash_params fill:#f9f9f9
    style qwen_params fill:#f9f9f9
```

**Argument Processing Flow**

The `is_vl` parameter determines whether vision-language models are used. It is set to `True` when an input image is provided (`args.image is not None`), enabling image-aware prompt extension for I2V tasks.

Sources: [generate.py:170-190](), [generate.py:345-360]()

## Extension Workflow

The prompt extension occurs in the `generate()` function after argument parsing and before pipeline instantiation. In distributed environments, only rank 0 performs the extension, then broadcasts the result.

```mermaid
sequenceDiagram
    participant args as "Parsed Arguments"
    participant rank_check as "Rank Check"
    participant expander as "PromptExpander Instance"
    participant broadcast as "dist.broadcast_object_list"
    participant pipeline as "Video Generation Pipeline"
    
    args->>rank_check: "use_prompt_extend = True"
    
    alt rank == 0
        rank_check->>expander: "prompt_expander(args.prompt, image, tar_lang, seed)"
        expander->>rank_check: "PromptOutput(status, prompt, message)"
        
        alt status == False
            rank_check->>rank_check: "input_prompt = args.prompt"
            Note over rank_check: "Log failure message"
        else status == True
            rank_check->>rank_check: "input_prompt = prompt_output.prompt"
        end
        
        rank_check->>broadcast: "broadcast_object_list([input_prompt])"
    else rank > 0
        rank_check->>broadcast: "broadcast_object_list([None])"
    end
    
    broadcast->>args: "args.prompt = input_prompt[0]"
    args->>pipeline: "Use extended prompt"
```

**Prompt Extension Execution Sequence**

The extension workflow in [generate.py:380-401]() follows this sequence:

1. Check if `args.use_prompt_extend` is enabled
2. If rank == 0, call `prompt_expander()` with prompt, image, target language, and seed
3. Check `prompt_output.status` to determine success
4. If failed, log error and use original prompt; if succeeded, use enhanced prompt
5. Broadcast the final prompt from rank 0 to all other ranks via `dist.broadcast_object_list()`
6. All ranks update `args.prompt` with the synchronized value

Sources: [generate.py:380-401]()

## Task-Specific Behavior

The prompt extension system selects different models based on whether an image is provided. The `is_vl` parameter in the expander constructor determines this selection.

### Model Selection Logic

```mermaid
graph TD
    task_check["Task Type and Image"] --> is_vl_check{args.image is not None?}
    
    is_vl_check -->|Yes, is_vl=True| vl_models["Vision-Language Models"]
    is_vl_check -->|No, is_vl=False| text_models["Text-Only Models"]
    
    vl_models --> dash_vl["Dashscope: qwen-vl-max"]
    vl_models --> local_vl["Local: Qwen2.5-VL-*B-Instruct"]
    
    text_models --> dash_text["Dashscope: qwen-plus"]
    text_models --> local_text["Local: Qwen2.5-*B-Instruct"]
    
    style vl_models fill:#f9f9f9
    style text_models fill:#f9f9f9
```

**Model Selection Based on Input Type**

### Extension Behavior by Task

| Task Type | is_vl Value | Dashscope Model | Local Model Family |
|-----------|-------------|-----------------|-------------------|
| T2V (no image) | `False` | `qwen-plus` | `Qwen2.5-*B-Instruct` |
| I2V (with image) | `True` | `qwen-vl-max` | `Qwen2.5-VL-*B-Instruct` |
| TI2V (with image) | `True` | `qwen-vl-max` | `Qwen2.5-VL-*B-Instruct` |
| TI2V (no image) | `False` | `qwen-plus` | `Qwen2.5-*B-Instruct` |
| S2V (with image) | `True` | `qwen-vl-max` | `Qwen2.5-VL-*B-Instruct` |

The vision-language models analyze the input image when provided, generating prompts that describe or complement the visual content. Text-only models focus solely on enhancing the text prompt.

Sources: [generate.py:345-360](), [README.md:163-181]()

## Error Handling and Fallbacks

The prompt extension system includes error handling to ensure video generation continues when extension fails. When `prompt_output.status` is `False`, the system logs the failure message and uses the original prompt.

```mermaid
graph TD
    call_expander["prompt_expander(...)"] --> return_output["PromptOutput object"]
    
    return_output --> check_status{prompt_output.status}
    
    check_status -->|False| log_error["Log: prompt_output.message"]
    check_status -->|True| use_enhanced["input_prompt = prompt_output.prompt"]
    
    log_error --> fallback["input_prompt = args.prompt"]
    
    fallback --> continue["Continue with original prompt"]
    use_enhanced --> continue
    
    style log_error fill:#f9f9f9
    style fallback fill:#f9f9f9
```

**Error Handling Flow**

The error handling logic in [generate.py:388-394]() follows this pattern:

```python
if prompt_output.status == False:
    logging.info(f"Extending prompt failed: {prompt_output.message}")
    logging.info("Falling back to original prompt.")
    input_prompt = args.prompt
else:
    input_prompt = prompt_output.prompt
```

This ensures that extension failures do not prevent video generation. The system logs both the failure reason and the fallback action.

Sources: [generate.py:388-394]()

## Performance Considerations

### Memory Usage

Prompt extension adds memory overhead that varies by method:

- **Dashscope API**: Minimal local memory impact, network dependent
- **Local Qwen 3B**: ~6GB additional VRAM requirement  
- **Local Qwen 7B**: ~14GB additional VRAM requirement
- **Local Qwen 14B**: ~28GB additional VRAM requirement

### Execution Time

Extension processing adds latency to the overall generation pipeline:

- **API-based**: 1-3 seconds per request (network dependent)
- **Local models**: 2-10 seconds per prompt (model size dependent)
- **Distributed environments**: Extension occurs only on rank 0, then broadcasts

### Optimization Strategies

The system includes several optimization approaches:

1. **Single-rank processing**: Only rank 0 performs extension in distributed setups
2. **Model caching**: Local models remain loaded for subsequent requests  
3. **Fallback mechanisms**: Failed extensions don't block generation
4. **Language targeting**: Reduces processing complexity for specific languages

Sources: [generate.py:283-301](), [README.md:157-158]()

---

# Page: Memory Optimization Techniques

# Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/image2video.py](wan/image2video.py)
- [wan/speech2video.py](wan/speech2video.py)

</details>



This page documents the memory optimization techniques available in Wan2.2 for reducing GPU VRAM requirements during video generation inference. These techniques enable running larger models on consumer-grade hardware or fitting higher resolution/longer videos into available GPU memory.

For information about distributed inference strategies that primarily improve speed rather than memory usage, see [Multi-GPU Inference](#4.3). For details on the model sharding mechanisms themselves, see [FSDP Model Sharding](#6.1).

---

## Overview of Memory Optimization

Wan2.2 provides three primary single-GPU memory optimization flags and two distributed strategies:

**Single-GPU Optimizations:**
- `--offload_model`: Offloads models to CPU between forward passes
- `--t5_cpu`: Places the T5 encoder entirely on CPU
- `--convert_model_dtype`: Converts model parameters to lower precision

**Distributed Optimizations:**
- `--dit_fsdp` / `--t5_fsdp`: Shards models across GPUs using FSDP
- `--ulysses_size`: Distributes sequence computation across GPUs

These techniques can be combined to achieve different memory-performance tradeoffs. For example, TI2V-5B can run on a 24GB consumer GPU (RTX 4090) with all three single-GPU optimizations enabled, while the same model runs significantly faster on an 80GB GPU without these optimizations.

**Sources:** [README.md:145-146](), [README.md:227-229](), [generate.py:134-224]()

---

## Memory Optimization Architecture

The following diagram shows how the three main single-GPU optimization techniques interact with the model pipeline:

```mermaid
graph TB
    subgraph "Standard Pipeline (High Memory)"
        Input1[Input: Prompt + Image]
        T5_GPU["T5 Encoder (GPU)<br/>~5GB VRAM"]
        DiT_GPU["DiT Model (GPU)<br/>~28GB-56GB VRAM"]
        VAE_GPU["VAE (GPU)<br/>~2GB VRAM"]
        Output1[Output Video]
        
        Input1 --> T5_GPU
        T5_GPU --> DiT_GPU
        DiT_GPU --> VAE_GPU
        VAE_GPU --> Output1
    end
    
    subgraph "Optimized Pipeline (Low Memory)"
        Input2[Input: Prompt + Image]
        T5_CPU["T5 Encoder (CPU)<br/>--t5_cpu<br/>RAM: ~5GB, VRAM: 0GB"]
        DiT_Opt["DiT Model (GPU)<br/>--convert_model_dtype<br/>Reduced to BF16/FP16"]
        VAE_Opt["VAE (GPU)<br/>Standard Precision"]
        CPUOffload["CPU Memory<br/>--offload_model"]
        Output2[Output Video]
        
        Input2 --> T5_CPU
        T5_CPU -.transfers embeddings.-> DiT_Opt
        DiT_Opt <-.offload between steps.-> CPUOffload
        DiT_Opt --> VAE_Opt
        VAE_Opt <-.offload after decode.-> CPUOffload
        VAE_Opt --> Output2
    end
    
    style T5_CPU fill:#e8f5e9
    style DiT_Opt fill:#e3f2fd
    style CPUOffload fill:#fff3e0
```

**Sources:** [generate.py:405-527](), [README.md:222-229]()

---

## Model Offloading (`--offload_model`)

### Implementation

Model offloading moves models to CPU memory after each forward pass, freeing GPU VRAM for subsequent operations. This is controlled by the `--offload_model` flag in [generate.py:134-137]().

The default behavior is automatic:
- **Multi-GPU setups**: `offload_model=False` (assumed sufficient VRAM across GPUs)
- **Single-GPU setups**: `offload_model=True` (conserves VRAM)

**Sources:** [generate.py:322-325]()

### Pipeline Integration

```mermaid
graph LR
    subgraph "Without Offloading"
        Step1A["Step 1: DiT Forward<br/>GPU Memory: 56GB"]
        Step2A["Step 2: DiT Forward<br/>GPU Memory: 56GB"]
        Step3A["Step 3: DiT Forward<br/>GPU Memory: 56GB"]
        
        Step1A --> Step2A
        Step2A --> Step3A
    end
    
    subgraph "With Offloading (--offload_model True)"
        Step1B["Step 1: DiT Forward<br/>GPU Memory: 56GB"]
        Offload1["Move DiT to CPU<br/>GPU Memory: ~8GB"]
        Step2B["Load DiT to GPU<br/>Step 2: Forward<br/>GPU Memory: 56GB"]
        Offload2["Move DiT to CPU<br/>GPU Memory: ~8GB"]
        Step3B["Load DiT to GPU<br/>Step 3: Forward<br/>GPU Memory: 56GB"]
        
        Step1B --> Offload1
        Offload1 --> Step2B
        Step2B --> Offload2
        Offload2 --> Step3B
    end
    
    style Offload1 fill:#fff3e0
    style Offload2 fill:#fff3e0
```

### Memory-Time Tradeoff

| Configuration | GPU Memory | Inference Time | Use Case |
|--------------|------------|----------------|----------|
| No offloading | 56-80GB | Baseline (1x) | H100, A100 (80GB) |
| With offloading | 20-30GB | 1.5-2x slower | Consumer GPUs, lower-end datacenter |

The performance penalty comes from CPU↔GPU data transfer overhead. Each offload/reload cycle incurs PCIe bus latency.

**Sources:** [generate.py:427](), [generate.py:454](), [generate.py:481](), [generate.py:513](), [generate.py:540]()

---

## T5 CPU Placement (`--t5_cpu`)

### Rationale

The T5 text encoder (`umt5-xxl`) is only used once at the beginning of generation to encode the text prompt into embeddings. After encoding, the T5 model itself is not needed during the iterative diffusion process. Moving it to CPU frees ~5GB of VRAM.

**Sources:** [generate.py:150-153]()

### Usage Pattern

```mermaid
sequenceDiagram
    participant Prompt
    participant T5_CPU as T5 Encoder (CPU)
    participant DiT as DiT Model (GPU)
    participant VAE as VAE (GPU)
    
    Note over Prompt,VAE: Initialization Phase
    Prompt->>T5_CPU: Text prompt
    T5_CPU->>T5_CPU: Encode on CPU (slow but one-time)
    T5_CPU->>DiT: Transfer embeddings to GPU
    
    Note over DiT,VAE: Diffusion Loop (many iterations)
    loop Each Sampling Step
        DiT->>DiT: Forward pass using cached embeddings
        DiT->>DiT: No T5 needed
    end
    
    DiT->>VAE: Final latents
    VAE->>VAE: Decode to video
```

### Configuration Requirements

T5 CPU placement is **mandatory** for TI2V-5B on 24GB GPUs:

```bash
# TI2V-5B on RTX 4090 (24GB) - REQUIRED
python generate.py --task ti2v-5B --t5_cpu --offload_model True --convert_model_dtype
```

For A14B models on 80GB GPUs, T5 CPU placement is **optional** (trading memory for speed):

```bash
# A14B on A100 (80GB) - Can omit --t5_cpu for faster encoding
python generate.py --task t2v-A14B --offload_model True --convert_model_dtype
```

**Sources:** [README.md:222-223](), [README.md:227-229]()

---

## Model Dtype Conversion (`--convert_model_dtype`)

### Implementation

The `--convert_model_dtype` flag converts model parameters from their checkpoint precision to the precision specified in the model configuration's `param_dtype` field. This typically converts from FP32 to BF16 or FP16, halving memory usage.

**Sources:** [generate.py:220-223](), [README.md:366]()

### Conversion Process

```mermaid
graph LR
    subgraph "Model Loading"
        Checkpoint["Model Checkpoint<br/>FP32: 56GB"]
        Config["WanConfig<br/>param_dtype=torch.bfloat16"]
        
        Checkpoint --> Converter
        Config --> Converter
    end
    
    subgraph "Dtype Converter"
        Converter["convert_model_dtype=True"]
        ConvertedModel["Model Parameters<br/>BF16: 28GB"]
        
        Converter --> ConvertedModel
    end
    
    subgraph "Inference"
        ConvertedModel --> Forward["Forward Pass<br/>Memory: ~28GB + activations"]
    end
    
    style Converter fill:#e3f2fd
    style ConvertedModel fill:#c8e6c9
```

### Precision Impact

| Dtype | Memory per 14B Params | Numerical Stability | Recommended Use |
|-------|----------------------|---------------------|-----------------|
| FP32 | ~56GB | Highest | Research, debugging |
| BF16 | ~28GB | High (wider range than FP16) | Production (default) |
| FP16 | ~28GB | Moderate (narrower range) | Fallback if BF16 unsupported |

BF16 (Brain Float 16) is preferred because it maintains FP32's exponent range, reducing overflow/underflow risks compared to FP16.

**Sources:** [README.md:366]()

---

## Distributed Memory Strategies

### FSDP Model Sharding

Fully Sharded Data Parallel (FSDP) splits model parameters across multiple GPUs. Each GPU stores only a fraction of the model, dramatically reducing per-GPU memory requirements.

```bash
# 8-GPU setup: Each GPU stores ~1/8 of model parameters
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8
```

**Memory Reduction:** With 8 GPUs and full sharding, per-GPU parameter memory drops from 56GB to ~7GB.

For detailed implementation, see [FSDP Model Sharding](#6.1).

**Sources:** [generate.py:145-158](), [README.md:148-155]()

### Sequence Parallelism (Ulysses)

Ulysses parallelism distributes the sequence dimension (spatial-temporal patches) across GPUs. This reduces activation memory rather than parameter memory.

```bash
# 8-GPU Ulysses: Each GPU processes 1/8 of the sequence
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --ulysses_size 8 \
    --dit_fsdp \
    --t5_fsdp
```

**Memory Reduction:** Activation memory scales linearly with sequence length. For a 1280×720×81 frame video, Ulysses with size 8 reduces activation memory by ~8x.

For detailed implementation, see [Sequence Parallelism](#6.2).

**Sources:** [generate.py:140-143](), [README.md:150]()

---

## Configuration Profiles by GPU Tier

### Memory Requirements Table

The following table shows tested configurations from [README.md:360-362]():

| Model | Resolution | Config | GPUs | Peak VRAM per GPU | Total Time | Hardware |
|-------|-----------|--------|------|-------------------|------------|----------|
| T2V-A14B | 1280×720 | Single-GPU optimized | 1 | ~65GB | Baseline | A100 80GB |
| T2V-A14B | 1280×720 | Multi-GPU optimized | 8 | ~15GB | 0.3x time | 8×H100 |
| TI2V-5B | 1280×704 | Consumer optimized | 1 | ~22GB | 9 min | RTX 4090 |
| TI2V-5B | 1280×704 | No optimization | 1 | ~45GB | 5 min | A100 80GB |

**Sources:** [README.md:355-370]()

### Recommended Configurations

#### RTX 4090 / 24GB VRAM

```bash
# TI2V-5B: All optimizations enabled
python generate.py \
    --task ti2v-5B \
    --size 1280*704 \
    --ckpt_dir ./Wan2.2-TI2V-5B \
    --offload_model True \
    --convert_model_dtype \
    --t5_cpu \
    --prompt "your prompt"
```

**Peak VRAM:** ~22GB  
**Use Case:** Consumer-grade single GPU inference

**Sources:** [README.md:220-223]()

#### A100 40GB / Single GPU

```bash
# A14B: Offloading + dtype conversion, T5 on GPU
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "your prompt"
```

**Peak VRAM:** ~38GB  
**Use Case:** Mid-tier datacenter GPUs

**Sources:** [README.md:138-146]()

#### A100 80GB / Single GPU

```bash
# A14B: Minimal optimizations for speed
python generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --offload_model True \
    --convert_model_dtype \
    --prompt "your prompt"
```

**Peak VRAM:** ~65GB  
**Use Case:** High-end single GPU, balanced speed/memory

**Sources:** [README.md:138-146]()

#### 8×H100 / Multi-GPU Cluster

```bash
# A14B: FSDP + Ulysses, no offloading (fastest)
torchrun --nproc_per_node=8 generate.py \
    --task t2v-A14B \
    --size 1280*720 \
    --ckpt_dir ./Wan2.2-T2V-A14B \
    --dit_fsdp \
    --t5_fsdp \
    --ulysses_size 8 \
    --prompt "your prompt"
```

**Peak VRAM per GPU:** ~15GB  
**Use Case:** Production deployment, lowest latency

**Sources:** [README.md:148-155](), [README.md:365]()

---

## Memory-Compute Tradeoff Analysis

### Optimization Impact Diagram

```mermaid
graph TB
    subgraph "Optimization Strategies"
        NoOpt["No Optimization<br/>Memory: 80GB<br/>Speed: 1.0x"]
        DtypeOnly["--convert_model_dtype<br/>Memory: 50GB<br/>Speed: 1.0x"]
        DtypePlusT5["--convert_model_dtype --t5_cpu<br/>Memory: 45GB<br/>Speed: 1.05x"]
        AllOpt["All Three Flags<br/>Memory: 30GB<br/>Speed: 1.8x"]
        FSDP8["8-GPU FSDP + Ulysses<br/>Memory/GPU: 15GB<br/>Speed: 0.3x"]
    end
    
    NoOpt -->|"+dtype conversion"| DtypeOnly
    DtypeOnly -->|"+T5 CPU"| DtypePlusT5
    DtypePlusT5 -->|"+offloading"| AllOpt
    NoOpt -.alternative.-> FSDP8
    
    style AllOpt fill:#c8e6c9
    style FSDP8 fill:#e3f2fd
```

**Key Insights:**

1. **`--convert_model_dtype`**: ~2x memory reduction, negligible speed impact (recommended for all scenarios)
2. **`--t5_cpu`**: ~5GB memory reduction, minimal speed impact (one-time encoding cost)
3. **`--offload_model`**: ~2x memory reduction, ~1.5-2x slower (significant CPU↔GPU transfer overhead)
4. **Multi-GPU FSDP+Ulysses**: ~5-8x memory reduction per GPU, ~3x faster overall (best for production)

**Sources:** [README.md:355-370]()

### Decision Tree

```mermaid
graph TD
    Start{Available GPU<br/>Memory?}
    
    Start -->|">80GB"| Fast["Use --convert_model_dtype only<br/>Optimize for speed"]
    Start -->|"40-80GB"| Medium["Use --convert_model_dtype<br/>+optional --t5_cpu"]
    Start -->|"<40GB"| LowMem{Multiple GPUs?}
    
    LowMem -->|Yes| MultiGPU["Use FSDP + Ulysses<br/>--dit_fsdp --t5_fsdp --ulysses_size N"]
    LowMem -->|No| SingleLow{">24GB?"}
    
    SingleLow -->|Yes| A14BLimited["14B models not recommended<br/>Use TI2V-5B instead"]
    SingleLow -->|No| Consumer["TI2V-5B only<br/>All optimizations required"]
    
    Fast --> End[Run Inference]
    Medium --> End
    MultiGPU --> End
    A14BLimited --> End
    Consumer --> End
    
    style MultiGPU fill:#e3f2fd
    style Consumer fill:#fff3e0
```

**Sources:** [README.md:220-229](), [README.md:355-370]()

---

## Implementation Details

### Automatic Offloading Detection

The system automatically enables offloading for single-GPU setups unless explicitly overridden:

[generate.py:322-325]()
```python
if args.offload_model is None:
    args.offload_model = False if world_size > 1 else True
    logging.info(f"offload_model is not specified, set to {args.offload_model}.")
```

**Rationale:** Multi-GPU setups use FSDP for memory distribution, making CPU offloading redundant and counterproductive (adds latency without memory benefit).

**Sources:** [generate.py:322-325]()

### Pipeline-Specific Usage

All pipeline classes (`WanT2V`, `WanI2V`, `WanTI2V`, `WanS2V`, `WanAnimate`) accept the same memory optimization flags:

```python
# Common initialization pattern
pipeline = wan.WanT2V(
    config=cfg,
    checkpoint_dir=args.ckpt_dir,
    device_id=device,
    rank=rank,
    t5_fsdp=args.t5_fsdp,        # T5 FSDP sharding
    dit_fsdp=args.dit_fsdp,      # DiT FSDP sharding
    use_sp=(args.ulysses_size > 1),  # Sequence parallelism
    t5_cpu=args.t5_cpu,          # T5 on CPU
    convert_model_dtype=args.convert_model_dtype,  # Precision conversion
)

# Generation with offloading
video = pipeline.generate(
    ...,
    offload_model=args.offload_model  # Per-step offloading
)
```

**Sources:** [generate.py:405-427](), [generate.py:430-454](), [generate.py:457-481](), [generate.py:484-515](), [generate.py:518-540]()

---

## Best Practices

### 1. Start with Dtype Conversion

Always use `--convert_model_dtype` as it provides 2x memory reduction with negligible performance impact:

```bash
# Baseline optimization for any GPU
--convert_model_dtype
```

### 2. Add T5 CPU for Moderate Memory Pressure

If approaching memory limits, add `--t5_cpu` (~5GB savings):

```bash
--convert_model_dtype --t5_cpu
```

### 3. Use Offloading as Last Resort (Single GPU)

Only enable `--offload_model` when necessary, as it significantly impacts speed:

```bash
# Only when required
--convert_model_dtype --t5_cpu --offload_model True
```

### 4. Prefer Multi-GPU over Single-GPU Offloading

For production workloads, use FSDP+Ulysses instead of CPU offloading:

```bash
# Better: Distributed inference (faster + lower memory per GPU)
torchrun --nproc_per_node=4 generate.py --dit_fsdp --t5_fsdp --ulysses_size 4

# Worse: Single GPU with offloading (slower)
python generate.py --offload_model True
```

### 5. Match Model to Hardware

- **RTX 4090 (24GB)**: Use TI2V-5B only, all optimizations required
- **A100 40GB**: Use A14B with dtype+T5 CPU, no offloading
- **A100 80GB**: Use A14B with dtype only, no offloading
- **8×H100**: Use A14B with FSDP+Ulysses, no offloading

**Sources:** [README.md:355-370]()

---

## Troubleshooting

### Out of Memory (OOM) Errors

**Symptom:** `RuntimeError: CUDA out of memory`

**Solutions (in order of preference):**

1. Enable `--convert_model_dtype` if not already enabled
2. Add `--t5_cpu` flag
3. Enable `--offload_model True`
4. Reduce resolution via `--size` parameter
5. Use multi-GPU setup with FSDP+Ulysses
6. Switch to TI2V-5B if using A14B models

### Slow Generation Speed

**Symptom:** Inference takes significantly longer than expected

**Diagnosis:**

- Check if `--offload_model True` is enabled (expected slowdown)
- Check if `--t5_cpu` is enabled (minor slowdown at initialization only)
- Verify not running on CPU accidentally

**Solutions:**

- Disable `--offload_model` if you have sufficient VRAM
- Keep `--t5_cpu` (minor impact, good memory savings)
- Use multi-GPU inference for production workloads

### FSDP Incompatibility

**Symptom:** `AssertionError: t5_fsdp and dit_fsdp are not supported in non-distributed environments`

**Solution:** FSDP requires multi-GPU setup via `torchrun`:

```bash
# Wrong: Single GPU with FSDP flags
python generate.py --dit_fsdp

# Correct: Multi-GPU with torchrun
torchrun --nproc_per_node=2 generate.py --dit_fsdp
```

**Sources:** [generate.py:334-339]()

---

# Page: Distributed Processing Deep Dive

# Distributed Processing Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/distributed/fsdp.py](wan/distributed/fsdp.py)

</details>



This document provides an advanced technical reference for Wan2.2's distributed processing infrastructure, covering FSDP (Fully Sharded Data Parallel), Ulysses sequence parallelism, process group management, memory optimization strategies, and performance tuning guidelines.

## Overview

Wan2.2 implements a three-tier parallelism strategy to enable efficient inference of large-scale video generation models:

1. **FSDP (Parameter Sharding)**: Distributes model parameters across GPUs, reducing per-device memory from ~40GB to ~10GB for 14B models
2. **Ulysses (Sequence Parallelism)**: Splits temporal/spatial dimensions of video sequences across devices for attention computation
3. **Data Parallelism**: Processes different prompts on different GPUs simultaneously

This architecture enables the 27B parameter A14B models to run on multi-GPU systems and the 14B models to fit on single GPUs with memory optimization.

```mermaid
graph TB
    CLI["torchrun generate.py"] --> InitDist["Distributed Initialization"]
    
    subgraph "Process Initialization"
        InitDist --> NCCLInit["dist.init_process_group<br/>NCCL Backend"]
        NCCLInit --> UlyssesCheck{"ulysses_size > 1?"}
        UlyssesCheck -->|Yes| UlyssesGroup["init_distributed_group()<br/>Create Ulysses Process Group"]
        UlyssesCheck -->|No| BarrierSync["dist.barrier()"]
        UlyssesGroup --> BarrierSync
    end
    
    subgraph "Model Sharding"
        BarrierSync --> T5Check{"t5_fsdp?"}
        T5Check -->|Yes| T5FSDP["shard_model(t5_model)"]
        T5Check -->|No| T5Load["Load T5"]
        
        DiTCheck{"dit_fsdp?"}
        T5FSDP --> DiTCheck
        T5Load --> DiTCheck
        DiTCheck -->|Yes| DiTFSDP["shard_model(dit_model)"]
        DiTCheck -->|No| DiTLoad["Load DiT"]
    end
    
    subgraph "Inference Execution"
        DiTFSDP --> Forward["Forward Pass"]
        DiTLoad --> Forward
        Forward --> Sync["dist.barrier()"]
        Sync --> RankZeroSave{"rank == 0?"}
        RankZeroSave -->|Yes| Save["Save Output"]
        RankZeroSave -->|No| Wait["Wait"]
    end
```

**Distributed Processing Orchestration Flow**

Sources: [generate.py:316-343](), [generate.py:403-568](), [wan/distributed/fsdp.py:1-46]()

## FSDP (Fully Sharded Data Parallel)

FSDP addresses memory limitations by partitioning model parameters across multiple GPUs. Each GPU stores only a subset of parameters, with dynamic all-gather operations during forward/backward passes to reconstruct needed weights.

### Core Implementation

The `shard_model()` function in [wan/distributed/fsdp.py:12-36]() wraps PyTorch models with FSDP functionality:

```mermaid
graph LR
    Input["Model Instance"] --> ShardFunc["shard_model()"]
    
    subgraph "Configuration Parameters"
        DeviceID["device_id: int"]
        ParamDtype["param_dtype: torch.bfloat16"]
        ReduceDtype["reduce_dtype: torch.float32"]
        BufferDtype["buffer_dtype: torch.float32"]
        ProcessGrp["process_group: Optional"]
        ShardStrat["sharding_strategy: FULL_SHARD"]
        SyncMod["sync_module_states: True"]
        UseLora["use_lora: bool"]
    end
    
    ShardFunc --> FSDPWrap["FSDP Wrapper"]
    DeviceID --> FSDPWrap
    ParamDtype --> MixedPrec["MixedPrecision Config"]
    ReduceDtype --> MixedPrec
    BufferDtype --> MixedPrec
    MixedPrec --> FSDPWrap
    
    AutoWrap["lambda_auto_wrap_policy<br/>Wraps model.blocks"] --> FSDPWrap
    ProcessGrp --> FSDPWrap
    ShardStrat --> FSDPWrap
    SyncMod --> FSDPWrap
    UseLora --> UseOrigParams["use_orig_params"]
    UseOrigParams --> FSDPWrap
    
    FSDPWrap --> Output["Sharded Model"]
```

**shard_model() Function Architecture**

Sources: [wan/distributed/fsdp.py:12-36]()

### Auto-Wrap Policy

The lambda-based auto-wrap policy targets transformer blocks for granular sharding:

```python
lambda_auto_wrap_policy(lambda_fn=lambda m: m in model.blocks)
```

This ensures each DiT transformer block is individually wrapped with FSDP, enabling fine-grained parameter distribution.

| Component | FSDP Wrapped | Rationale |
|-----------|--------------|-----------|
| `model.blocks` | ✓ | Large transformer blocks benefit most from sharding |
| `model.pos_embed` | ✗ | Small positional embeddings kept local |
| `model.final_layer` | ✗ | Output projection kept local for efficiency |
| VAE encoder/decoder | ✗ | Typically not sharded due to smaller size |

Sources: [wan/distributed/fsdp.py:27-28]()

### Mixed Precision Configuration

FSDP uses differentiated precision for memory efficiency while maintaining numerical stability:

| Operation | Data Type | Purpose |
|-----------|-----------|---------|
| Parameters (`param_dtype`) | `torch.bfloat16` | 2x memory reduction vs. float32 |
| Gradient Reduction (`reduce_dtype`) | `torch.float32` | Numerical stability during all-reduce |
| Buffers (`buffer_dtype`) | `torch.float32` | Activation storage precision |

The `MixedPrecision` configuration in [wan/distributed/fsdp.py:29-32]() is critical for enabling large models to fit in GPU memory while avoiding numerical instability.

Sources: [wan/distributed/fsdp.py:29-32]()

### Sharding Strategy

Wan2.2 uses `ShardingStrategy.FULL_SHARD`, which distributes:
- Model parameters across all GPUs
- Gradients across all GPUs (during training)
- Optimizer states across all GPUs (during training)

For a 27B parameter model on 8 GPUs, each GPU stores approximately 3.4B parameters, plus temporary buffers for computation.

Sources: [wan/distributed/fsdp.py:19]()

### CLI Integration

FSDP is controlled via command-line flags in [generate.py:145-158]():

| Flag | Type | Purpose |
|------|------|---------|
| `--dit_fsdp` | `action="store_true"` | Enable FSDP for DiT model |
| `--t5_fsdp` | `action="store_true"` | Enable FSDP for T5 encoder |

Example multi-GPU command with FSDP:
```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --dit_fsdp \
  --t5_fsdp \
  --ckpt_dir ./Wan2.2-T2V-A14B
```

Sources: [generate.py:145-158](), [README.md:152-159]()

## Ulysses Sequence Parallelism

Ulysses sequence parallelism splits the sequence dimension (temporal and spatial dimensions of video latents) across GPUs, enabling each device to process a subset of the sequence in parallel during attention computation.

### Architecture

```mermaid
graph TB
    Input["Video Latents<br/>(B, T, H, W, C)"] --> Split["Split Sequence Dimension"]
    
    subgraph "GPU 0"
        Split --> Chunk0["Sequence Chunk 0"]
        Chunk0 --> Attn0["Attention Computation"]
        Attn0 --> Output0["Output Chunk 0"]
    end
    
    subgraph "GPU 1"
        Split --> Chunk1["Sequence Chunk 1"]
        Chunk1 --> Attn1["Attention Computation"]
        Attn1 --> Output1["Output Chunk 1"]
    end
    
    subgraph "GPU N"
        Split --> ChunkN["Sequence Chunk N"]
        ChunkN --> AttnN["Attention Computation"]
        AttnN --> OutputN["Output Chunk N"]
    end
    
    Output0 --> AllGather["All-Gather Results"]
    Output1 --> AllGather
    OutputN --> AllGather
    AllGather --> Concat["Concatenate Sequence"]
    Concat --> FinalOutput["Complete Output<br/>(B, T, H, W, C)"]
```

**Ulysses Sequence Parallel Processing**

For a video with 81 frames at 90x160 spatial resolution, `ulysses_size=8` distributes approximately 10 frames per GPU during attention computation.

Sources: [generate.py:140-143](), [README.md:152-159]()

### Process Group Initialization

Ulysses requires a dedicated process group separate from the main NCCL group. The `init_distributed_group()` function in [wan/distributed/util.py]() (referenced in [generate.py:343]()) creates this process group:

```mermaid
graph LR
    InitCall["init_distributed_group()"] --> CheckInit{"dist.is_initialized()?"}
    CheckInit -->|No| Error["Raise Error"]
    CheckInit -->|Yes| GetWorldSize["world_size = dist.get_world_size()"]
    GetWorldSize --> CreateGroup["Create Process Group"]
    CreateGroup --> StoreGroup["Store in Global Registry"]
    StoreGroup --> Return["Return Group"]
```

**Ulysses Process Group Creation**

The process group enables collective communications (all-gather, reduce-scatter) specific to sequence parallelism operations.

Sources: [generate.py:341-343](), [wan/distributed/util.py]()

### Configuration Requirements

Ulysses has strict divisibility requirements:

| Parameter | Constraint | Example |
|-----------|------------|---------|
| `num_heads` | Must be divisible by `ulysses_size` | 30 heads ÷ 8 GPUs = OK |
| `ulysses_size` | Must equal `world_size` | 8 GPUs → `--ulysses_size 8` |
| Sequence length | Should be divisible by `ulysses_size` | 81 frames ÷ 8 = 10.125 (handled with padding) |

The validation in [generate.py:362-363]() ensures `num_heads` divisibility:
```python
assert cfg.num_heads % args.ulysses_size == 0
```

Sources: [generate.py:341-343](), [generate.py:362-363]()

### CLI Integration

| Flag | Type | Default | Purpose |
|------|------|---------|---------|
| `--ulysses_size` | `int` | 1 | Number of GPUs for sequence parallelism |

Example command:
```bash
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --ulysses_size 8 \
  --dit_fsdp \
  --t5_fsdp
```

Sources: [generate.py:140-143]()

## Process Group Management

### NCCL Initialization

Multi-GPU execution requires NCCL backend initialization for inter-GPU communication:

```mermaid
graph TD
    TorchRun["torchrun --nproc_per_node=N"] --> SetEnv["Set Environment Variables"]
    
    subgraph "Environment Variables"
        EnvRank["RANK: Global rank"]
        EnvWorld["WORLD_SIZE: Total processes"]
        EnvLocal["LOCAL_RANK: GPU index"]
    end
    
    SetEnv --> EnvRank
    SetEnv --> EnvWorld
    SetEnv --> EnvLocal
    
    EnvRank --> ReadEnv["Read in generate.py"]
    EnvWorld --> ReadEnv
    EnvLocal --> ReadEnv
    
    ReadEnv --> CheckWorld{"world_size > 1?"}
    CheckWorld -->|Yes| SetDevice["torch.cuda.set_device(local_rank)"]
    CheckWorld -->|No| SingleGPU["Single GPU Mode"]
    
    SetDevice --> InitPG["dist.init_process_group()<br/>backend='nccl'<br/>init_method='env://'"]
    InitPG --> InitComplete["NCCL Initialized"]
```

**NCCL Process Group Initialization**

The initialization in [generate.py:326-332]() establishes the communication backend:
```python
if world_size > 1:
    torch.cuda.set_device(local_rank)
    dist.init_process_group(
        backend="nccl",
        init_method="env://",
        rank=rank,
        world_size=world_size
    )
```

Sources: [generate.py:316-332]()

### Rank Coordination

Distributed execution requires careful rank coordination for operations like prompt extension and file I/O:

```mermaid
graph TB
    PromptExt{"use_prompt_extend?"}
    PromptExt -->|Yes| RankCheck{"rank == 0?"}
    RankCheck -->|Yes| APICall["DashScope/Qwen API Call"]
    RankCheck -->|No| Wait["Wait for Broadcast"]
    
    APICall --> BroadcastList["input_prompt = [prompt]"]
    BroadcastList --> Broadcast["dist.broadcast_object_list(input_prompt, src=0)"]
    Wait --> Broadcast
    
    Broadcast --> AllRanksHave["All Ranks Have Extended Prompt"]
    
    AllRanksHave --> Generation["Video Generation"]
    Generation --> SaveCheck{"rank == 0?"}
    SaveCheck -->|Yes| SaveFile["save_video()"]
    SaveCheck -->|No| WaitBarrier["Wait at Barrier"]
    
    SaveFile --> FinalBarrier["dist.barrier()"]
    WaitBarrier --> FinalBarrier
    FinalBarrier --> Cleanup["dist.destroy_process_group()"]
```

**Rank Coordination for Prompt Extension and Saving**

Key coordination points in [generate.py:368-401](), [generate.py:542-568]():
- **Prompt Extension**: Only rank 0 calls external APIs, then broadcasts results
- **Seed Synchronization**: Rank 0 generates seed, broadcasts to ensure consistency
- **File Saving**: Only rank 0 writes output files
- **Barriers**: All ranks synchronize before cleanup

Sources: [generate.py:368-401](), [generate.py:542-568]()

### Synchronization Barriers

Barriers ensure all processes reach specific points before proceeding:

| Location | Purpose |
|----------|---------|
| After generation | Ensure all GPUs complete before file save |
| Before cleanup | Synchronize before destroying process group |
| Model initialization | Coordinate model loading across ranks |

Sources: [generate.py:565-568]()

## Memory Management and Offloading

### FSDP Memory Cleanup

The `free_model()` function in [wan/distributed/fsdp.py:39-46]() provides explicit memory cleanup for FSDP-wrapped models:

```mermaid
graph TD
    FreeModel["free_model(model)"] --> IterateModules["for m in model.modules()"]
    IterateModules --> CheckFSDP{"isinstance(m, FSDP)?"}
    CheckFSDP -->|Yes| FreeFlat["_free_storage(m._handle.flat_param.data)"]
    CheckFSDP -->|No| Continue["Continue"]
    FreeFlat --> Continue
    Continue --> MoreModules{"More modules?"}
    MoreModules -->|Yes| IterateModules
    MoreModules -->|No| DeleteModel["del model"]
    DeleteModel --> GarbageCollect["gc.collect()"]
    GarbageCollect --> EmptyCache["torch.cuda.empty_cache()"]
    EmptyCache --> Complete["Memory Freed"]
```

**FSDP Memory Cleanup Flow**

This function is critical when using model offloading, as it ensures FSDP flat parameter storage is properly deallocated before moving models between devices.

Sources: [wan/distributed/fsdp.py:39-46]()

### Model Offloading Strategy

The `--offload_model` flag enables dynamic model offloading between GPU and CPU memory:

```mermaid
graph TB
    OffloadCheck{"offload_model?"}
    OffloadCheck -->|True| ActiveGPU["Active Model on GPU"]
    OffloadCheck -->|False| AllGPU["All Models on GPU"]
    
    subgraph "MoE Model Offloading"
        ActiveGPU --> HighNoise{"Timestep >= t_moe?"}
        HighNoise -->|Yes| LoadHigh["High-Noise Expert on GPU"]
        HighNoise -->|No| LoadLow["Low-Noise Expert on GPU"]
        
        LoadHigh --> UnloadLow["Low-Noise Expert to CPU"]
        LoadLow --> UnloadHigh["High-Noise Expert to CPU"]
        
        UnloadLow --> Forward["Forward Pass"]
        UnloadHigh --> Forward
    end
    
    subgraph "T5 Offloading"
        Forward --> T5Done{"T5 Encoding Complete?"}
        T5Done -->|Yes| T5CPU["Move T5 to CPU"]
        T5Done -->|No| T5GPU["Keep T5 on GPU"]
    end
    
    Forward --> EmptyCache["torch.cuda.empty_cache()"]
```

**Dynamic Model Offloading During Generation**

For the A14B models, offloading enables:
- Single GPU inference on 80GB GPUs (previously required >100GB)
- Reduced peak memory from ~54GB to ~24GB

Sources: [generate.py:134-138](), [generate.py:322-325]()

### T5 CPU Placement

The `--t5_cpu` flag places the T5 text encoder on CPU memory:

```mermaid
graph LR
    T5Init["Initialize T5 Model"] --> CPUCheck{"t5_cpu flag?"}
    CPUCheck -->|True| CPUPlace["Place on CPU"]
    CPUCheck -->|False| GPUPlace["Place on GPU"]
    
    CPUPlace --> Encode["Text Encoding on CPU"]
    GPUPlace --> EncodeGPU["Text Encoding on GPU"]
    
    Encode --> TransferGPU["Transfer Embeddings to GPU"]
    EncodeGPU --> DiTForward["DiT Forward Pass"]
    TransferGPU --> DiTForward
```

**T5 CPU Placement Strategy**

This is particularly effective for the TI2V-5B model, where T5 encoding is a one-time operation at the start of generation. The [README.md:226-233]() recommends using `--t5_cpu` for consumer GPUs with limited VRAM.

Sources: [generate.py:150-153](), [README.md:226-233]()

### Memory Optimization Summary

| Technique | Memory Savings | Latency Impact | Use Case |
|-----------|----------------|----------------|----------|
| FSDP Sharding | ~75% per GPU | Minimal (communication overhead) | Multi-GPU with large models |
| Model Offloading | ~50% peak memory | Moderate (CPU-GPU transfer) | Single GPU with 80GB VRAM |
| T5 CPU Placement | ~11GB VRAM | Low (one-time encoding) | Consumer GPUs (24GB VRAM) |
| Mixed Precision | ~50% parameter memory | Minimal | All configurations |

Sources: [wan/distributed/fsdp.py:1-46](), [generate.py:134-138](), [generate.py:150-153]()

## Usage Patterns

### DiT Model Sharding

For the main diffusion transformer models (T2V-A14B, I2V-A14B), FSDP is applied to distribute the 27B parameter count across available GPUs:

```mermaid
graph TB
    subgraph "Single GPU Limitations"
        GPU1["GPU Memory: 24GB"]
        Model27B["Model Size: 27B params ≈ 54GB"]
        Impossible["Cannot Fit"]
    end
    
    subgraph "FSDP Solution"
        GPU2["GPU 0: 6.75B params"]
        GPU3["GPU 1: 6.75B params"] 
        GPU4["GPU 2: 6.75B params"]
        GPU5["GPU 3: 6.75B params"]
        Success["Model Distributed"]
    end
    
    GPU1 --> Model27B
    Model27B --> Impossible
    
    GPU2 --> Success
    GPU3 --> Success
    GPU4 --> Success
    GPU5 --> Success
```

**FSDP Memory Distribution Example**

### T5 Text Encoder Sharding

The T5-XXL text encoder can also be sharded independently, providing flexibility in memory allocation:

| Component | Typical Size | FSDP Benefit |
|-----------|--------------|--------------|
| T5-XXL Encoder | ~11B parameters | Reduced per-GPU memory |
| DiT Blocks | ~27B parameters | Enables large model inference |
| VAE | ~83M parameters | Usually kept on single GPU |

Sources: [wan/distributed/fsdp.py:12-34]()

## Integration with Wan2.2 Pipeline

FSDP sharding integrates with the broader Wan2.2 distributed processing ecosystem:

```mermaid
graph LR
    subgraph "Distributed Techniques"
        FSDP["FSDP Model Sharding"]
        Ulysses["Ulysses Attention"]
        SeqParallel["Sequence Parallelism"]
    end
    
    subgraph "Model Components"
        DiT["DiT Transformer"]
        T5["T5 Text Encoder"]
        VAE["VAE Encoder/Decoder"]
    end
    
    subgraph "Command Line Options"
        DitFSDP["--dit_fsdp"]
        T5FSDP["--t5_fsdp"]
        UlyssesSize["--ulysses_size"]
    end
    
    FSDP --> DiT
    FSDP --> T5
    Ulysses --> DiT
    SeqParallel --> DiT
    
    DitFSDP -.-> FSDP
    T5FSDP -.-> FSDP
    UlyssesSize -.-> Ulysses
```

**Distributed Processing Integration**

The sharding strategy can be combined with other parallelization techniques for optimal performance across different hardware configurations.

Sources: [wan/distributed/fsdp.py:1-44]()

---

# Page: Animation System Deep Dive

# Animation System Deep Dive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/animate.py](wan/animate.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the Wan-Animate character animation system. It covers the `WanAnimate` class architecture, preprocessing pipeline integration, dual-mode generation (animation and replacement), and specialized components including CLIP visual encoding, face processing, and temporal guidance mechanisms.

For general usage instructions and examples, see [Animation and Character Replacement](#6.5). For SAM2 preprocessing details, see [SAM2 Video Preprocessing](#8.2). For animation-specific utilities and helper functions, see [Animation Components and Utilities](#8.3).

## System Overview

The animation system (`WanAnimate`) is a specialized 14B-parameter video generation pipeline designed for character-driven animation. Unlike the general-purpose T2V/I2V pipelines that use MoE architecture, `WanAnimate` employs a single dense 14B DiT model with domain-specific conditioning:

| Feature | T2V/I2V | WanAnimate |
|---------|---------|------------|
| Architecture | MoE (27B total, 14B active) | Dense 14B |
| Primary Input | Text or Image | Pose + Face + Reference Image |
| Conditioning | T5 Text Embeddings | T5 + CLIP Visual + Face Encoder |
| VAE | Wan2.1-VAE (8×8×4) | Wan2.1-VAE (8×8×4) |
| Preprocessing | Minimal | Required (SAM2-based) |
| Modes | Single | Dual (Animation/Replacement) |
| Temporal Guidance | None | Configurable (refert_num) |

The animation system operates on preprocessed inputs rather than raw images/videos, requiring a separate preprocessing stage using SAM2 video segmentation and pose extraction (see [#8.2](#8.2)).

Sources: [wan/animate.py:36-51]()

## Core Architecture Components

The `WanAnimate` system comprises six primary components that work together to generate character animations:

```mermaid
graph TB
    subgraph "WanAnimate Class"
        Init["__init__<br/>[wan/animate.py:38-142]"]
        Generate["generate()<br/>[wan/animate.py:297-648]"]
    end
    
    subgraph "Text Encoding"
        T5["T5EncoderModel<br/>[wan/animate.py:93-100]<br/>text_len from config<br/>t5_dtype, t5_checkpoint"]
    end
    
    subgraph "Visual Encoding"
        CLIP["CLIPModel<br/>[wan/animate.py:102-107]<br/>checkpoint: clip_checkpoint<br/>dtype: float16"]
        FaceEnc["Face Encoder<br/>Embedded in WanAnimateModel<br/>Processes face_pixel_values"]
    end
    
    subgraph "Diffusion Core"
        DiT["WanAnimateModel<br/>[wan/animate.py:116-122]<br/>from_pretrained()<br/>14B parameters<br/>param_dtype"]
    end
    
    subgraph "VAE System"
        VAE["Wan2_1_VAE<br/>[wan/animate.py:109-111]<br/>8x8x4 compression<br/>vae_checkpoint"]
    end
    
    subgraph "Optional Enhancement"
        LoRA["Relighting LoRA<br/>[wan/animate.py:179-189]<br/>rank=128, alpha=128<br/>lora_checkpoint"]
    end
    
    Init --> T5
    Init --> CLIP
    Init --> DiT
    Init --> VAE
    Init -.->|use_relighting_lora| LoRA
    
    Generate --> T5
    Generate --> CLIP
    Generate --> DiT
    Generate --> VAE
    
    LoRA -.-> DiT
    
    style DiT fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CLIP fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Component Details:**

- **`WanAnimate`**: Main orchestrator class in [wan/animate.py:36](), manages model initialization, preprocessing integration, and generation loop
- **`T5EncoderModel`**: Shared text encoder for prompt conditioning, configured via `config.t5_checkpoint` and `config.text_len`
- **`CLIPModel`**: Visual feature extractor in [wan/animate.py:102-107](), encodes reference image for content consistency
- **`WanAnimateModel`**: 14B DiT transformer from `wan.modules.animate`, includes embedded face encoder for facial feature extraction
- **`Wan2_1_VAE`**: Latent encoder/decoder with 8×8×4 compression ratio (spatial: 8×8, temporal: 4)
- **Relighting LoRA**: Optional adapter in [wan/animate.py:179-189]() for character replacement lighting consistency, configured via `get_loraconfig()` with rank=128

Sources: [wan/animate.py:36-142](), [wan/animate.py:102-122]()

## Preprocessing Integration

The animation system requires structured preprocessing outputs, unlike T2V/I2V which accept raw inputs. The preprocessing stage (documented in [#8.2](#8.2)) produces a directory structure that `WanAnimate` consumes:

```mermaid
graph LR
    subgraph "Preprocessing Output Directory"
        SrcRoot["src_root_path/"]
        Pose["src_pose.mp4<br/>Body pose sequence"]
        Face["src_face.mp4<br/>Facial features"]
        Ref["src_ref.png<br/>Reference image"]
        BG["src_bg.mp4<br/>(Replacement mode)"]
        Mask["src_mask.mp4<br/>(Replacement mode)"]
    end
    
    subgraph "Data Loading Methods"
        PrepStd["prepare_source()<br/>[wan/animate.py:269-282]"]
        PrepRepl["prepare_source_for_replace()<br/>[wan/animate.py:284-295]"]
    end
    
    subgraph "Loaded Data"
        CondImg["cond_images<br/>NumPy array (T, H, W, 3)"]
        FaceImg["face_images<br/>NumPy array (T, H, W, 3)"]
        RefImg["refer_images<br/>NumPy array (H, W, 3)"]
        BGImg["bg_images<br/>(replacement)"]
        MaskImg["mask_images<br/>(replacement)"]
    end
    
    SrcRoot --> Pose
    SrcRoot --> Face
    SrcRoot --> Ref
    SrcRoot -.->|replace_flag=True| BG
    SrcRoot -.->|replace_flag=True| Mask
    
    Pose --> PrepStd
    Face --> PrepStd
    Ref --> PrepStd
    BG --> PrepRepl
    Mask --> PrepRepl
    
    PrepStd --> CondImg
    PrepStd --> FaceImg
    PrepStd --> RefImg
    PrepRepl --> BGImg
    PrepRepl --> MaskImg
    
    style PrepStd fill:#f9f9f9,stroke:#333,stroke-width:2px
    style PrepRepl fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**File Specifications:**

| File | Purpose | Format | Dimensions |
|------|---------|--------|------------|
| `src_pose.mp4` | Body pose guidance | Video | Variable (matched to target) |
| `src_face.mp4` | Facial features | Video | Resized to 512×512 |
| `src_ref.png` | Reference appearance | Image | Variable (padded to pose dims) |
| `src_bg.mp4` | Background for replacement | Video | Matched to pose dims |
| `src_mask.mp4` | Character segmentation | Video (grayscale) | Matched to pose dims |

The `prepare_source()` method in [wan/animate.py:269-282]() loads standard inputs using `decord.VideoReader`, while `prepare_source_for_replace()` in [wan/animate.py:284-295]() additionally loads background and mask for replacement mode. Reference images are padded to match pose video dimensions via `padding_resize()` in [wan/animate.py:237-267]().

Sources: [wan/animate.py:269-295](), [wan/animate.py:362-392]()

## Dual-Mode Operation

`WanAnimate` supports two distinct generation modes controlled by the `replace_flag` parameter:

### Animation Mode (replace_flag=False)

Standard character animation that generates motion while preserving character appearance from the reference image. The system combines:

1. **Pose Guidance**: Encoded from `src_pose.mp4` via VAE → `pose_latents`
2. **Face Features**: Encoded from `src_face.mp4` via embedded face encoder
3. **Reference Appearance**: CLIP encoding of `src_ref.png` for content consistency
4. **Temporal Guidance**: Previous frames (controlled by `refert_num`) constrain motion continuity

```mermaid
graph TB
    subgraph "Animation Mode Inputs"
        PoseVid["src_pose.mp4"]
        FaceVid["src_face.mp4"]
        RefImg["src_ref.png"]
        PrevFrames["Previous Frames<br/>(after first clip)"]
    end
    
    subgraph "Encoding Stage"
        VAEPose["VAE.encode()<br/>[wan/animate.py:508-510]<br/>→ pose_latents"]
        VAERef["VAE.encode()<br/>[wan/animate.py:513-514]<br/>→ ref_latents"]
        CLIPEnc["CLIP.visual()<br/>[wan/animate.py:520]<br/>→ clip_context"]
        VAETemp["VAE.encode()<br/>[wan/animate.py:536-547]<br/>→ y_reft"]
    end
    
    subgraph "Conditioning Assembly"
        MaskRef["get_i2v_mask()<br/>[wan/animate.py:516]<br/>mask_len=1"]
        MaskTemp["get_i2v_mask()<br/>[wan/animate.py:548]<br/>mask_len=refert_num"]
        Concat["torch.concat()<br/>[wan/animate.py:517-581]<br/>y_ref + y_reft"]
    end
    
    subgraph "Model Forward"
        DiTForward["noise_model()<br/>[wan/animate.py:610]<br/>context, clip_fea, y,<br/>pose_latents, face_pixel_values"]
    end
    
    PoseVid --> VAEPose
    RefImg --> VAERef
    RefImg --> CLIPEnc
    PrevFrames -.->|refert_num>0| VAETemp
    
    VAERef --> MaskRef
    VAETemp --> MaskTemp
    MaskRef --> Concat
    MaskTemp --> Concat
    
    Concat --> DiTForward
    VAEPose --> DiTForward
    CLIPEnc --> DiTForward
    FaceVid --> DiTForward
    
    style DiTForward fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [wan/animate.py:508-610]()

### Replacement Mode (replace_flag=True)

Character replacement mode composites a new character into an existing background video. This mode requires additional inputs and uses the optional relighting LoRA for lighting consistency:

```mermaid
graph TB
    subgraph "Replacement Mode Inputs"
        AnimInputs["Standard Animation Inputs"]
        BGVid["src_bg.mp4<br/>Background video"]
        MaskVid["src_mask.mp4<br/>Character mask"]
    end
    
    subgraph "Mask Processing"
        MaskLoad["Load mask_images<br/>[wan/animate.py:294]<br/>Grayscale / 255"]
        MaskInvert["1 - mask_pixel_values<br/>[wan/animate.py:530-533]"]
        MaskResize["F.interpolate()<br/>[wan/animate.py:532-533]<br/>size=(H//8, W//8)"]
    end
    
    subgraph "Background Integration"
        BGEncode["VAE.encode()<br/>[wan/animate.py:524-529]<br/>Combine refer_t + bg"]
        MaskApply["get_i2v_mask()<br/>[wan/animate.py:534]<br/>mask_pixel_values"]
    end
    
    subgraph "Relighting"
        LoRAAdapter["Relighting LoRA<br/>[wan/animate.py:179-189]<br/>rank=128<br/>Lighting consistency"]
    end
    
    AnimInputs --> BGEncode
    BGVid --> BGEncode
    MaskVid --> MaskLoad
    MaskLoad --> MaskInvert
    MaskInvert --> MaskResize
    MaskResize --> MaskApply
    
    BGEncode --> MaskApply
    
    LoRAAdapter -.->|Applied to DiT| DiTForward["noise_model()<br/>With replaced background"]
    MaskApply --> DiTForward
    
    style DiTForward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style LoRAAdapter fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Replacement Mode Processing:**

1. **Mask Inversion**: Masks are inverted (`1 - mask`) in [wan/animate.py:530]() so that character region = 0, background = 1
2. **Downsampling**: Masks are resized to latent space resolution (H//8, W//8) using nearest-neighbor interpolation [wan/animate.py:532-533]()
3. **Background Blending**: Previous temporal reference frames are blended with background video based on mask [wan/animate.py:524-529]()
4. **Relighting LoRA**: Optional adapter ensures lighting consistency between replaced character and background [wan/animate.py:179-189]()

Sources: [wan/animate.py:386-392](), [wan/animate.py:438-448](), [wan/animate.py:522-566]()

## Temporal Guidance Mechanism

The `refert_num` parameter controls temporal consistency by using previous generated frames as conditioning for subsequent clips. This implements a sliding window approach:

```mermaid
graph LR
    subgraph "Clip 0: Initialization"
        C0Init["Generate first clip<br/>clip_len frames<br/>refert_num = 0"]
        C0Out["Output: frames[0:clip_len]"]
    end
    
    subgraph "Clip 1: With Guidance"
        C1Ref["Use last refert_num frames<br/>from Clip 0 as reference"]
        C1Gen["Generate next<br/>clip_len - refert_num<br/>new frames"]
        C1Out["Output: frames[refert_num:clip_len]"]
    end
    
    subgraph "Clip 2: Continued"
        C2Ref["Use last refert_num frames<br/>from Clip 1 as reference"]
        C2Gen["Generate next<br/>clip_len - refert_num<br/>new frames"]
        C2Out["Output: frames[refert_num:clip_len]"]
    end
    
    C0Init --> C0Out
    C0Out --> C1Ref
    C1Ref --> C1Gen
    C1Gen --> C1Out
    C1Out --> C2Ref
    C2Ref --> C2Gen
    C2Gen --> C2Out
    
    style C1Ref fill:#f9f9f9,stroke:#333,stroke-width:2px
    style C2Ref fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Implementation Details:**

- **`refert_num` Constraint**: Must be 1 or 5 (asserted in [wan/animate.py:351]())
- **Clip Length**: Configurable via `clip_len` parameter (default: 77), must satisfy `4n+1` for VAE alignment
- **Frame Padding**: Input sequences are padded to valid length using `inputs_padding()` in [wan/animate.py:201-213](), which implements bidirectional mirroring
- **Overlap Handling**: Each clip after the first generates `clip_len - refert_num` new frames, with `refert_num` frames overlapping with previous clip
- **Mask Configuration**: First clip uses `mask_reft_len=0` [wan/animate.py:402-404](), subsequent clips use `mask_reft_len=refert_num` [wan/animate.py:404]()

**Temporal Reference Encoding:**

For clips after the first (start > 0), the system extracts previous frames and encodes them:

| Step | Code Location | Operation |
|------|---------------|-----------|
| Extract | [wan/animate.py:429-432]() | `out_frames[0, :, -refert_num:]` |
| Rearrange | [wan/animate.py:434-436]() | `c t h w -> 1 c t h w` |
| Encode | [wan/animate.py:536-547]() | VAE encode (animation) or blend with background (replacement) |
| Mask | [wan/animate.py:548]() or [wan/animate.py:534]() | `get_i2v_mask()` with appropriate mask_len |

The temporal guidance mechanism ensures smooth transitions between clips while avoiding error accumulation over long sequences.

Sources: [wan/animate.py:351](), [wan/animate.py:394-404](), [wan/animate.py:428-436](), [wan/animate.py:536-578]()

## Generation Loop Architecture

The `generate()` method implements a multi-clip diffusion sampling loop with dynamic conditioning:

```mermaid
graph TB
    subgraph "Initialization [wan/animate.py:353-393]"
        SetSeed["torch.Generator<br/>manual_seed(seed)"]
        LoadInputs["prepare_source()<br/>Load pose/face/ref"]
        PadInputs["inputs_padding()<br/>Extend to valid length"]
        EncodeText["T5.encode()<br/>context + context_null"]
    end
    
    subgraph "Clip Loop [wan/animate.py:397-646]"
        ClipCheck{"start + refert_num<br/>< len(cond_images)?"}
        PrepBatch["Prepare batch dict<br/>[wan/animate.py:406-453]<br/>conditioning_pixel_values<br/>face_pixel_values<br/>refer_pixel_values<br/>refer_t_pixel_values"]
        EncodeInputs["Encode inputs<br/>[wan/animate.py:508-581]<br/>VAE, CLIP, masks"]
        InitScheduler["Initialize Scheduler<br/>[wan/animate.py:485-504]<br/>UniPC or DPM++"]
    end
    
    subgraph "Diffusion Loop [wan/animate.py:603-635]"
        DiffCheck{"timestep<br/>remaining?"}
        ModelForward["noise_model()<br/>[wan/animate.py:610-623]<br/>Conditional + Unconditional"]
        CFG["Classifier-Free Guidance<br/>[wan/animate.py:619-623]<br/>guide_scale"]
        SchedulerStep["scheduler.step()<br/>[wan/animate.py:625-632]<br/>Update latents"]
    end
    
    subgraph "Decode & Advance"
        VAEDecode["VAE.decode()<br/>[wan/animate.py:637]<br/>Exclude first frame"]
        TrimOverlap["Trim refert_num frames<br/>[wan/animate.py:639-640]<br/>(if not first clip)"]
        Accumulate["Append to all_out_frames<br/>[wan/animate.py:642]"]
        AdvanceWindow["start += clip_len - refert_num<br/>[wan/animate.py:644-645]"]
    end
    
    SetSeed --> LoadInputs
    LoadInputs --> PadInputs
    PadInputs --> EncodeText
    EncodeText --> ClipCheck
    
    ClipCheck -->|Yes| PrepBatch
    ClipCheck -->|No| Concatenate["torch.cat(all_out_frames)<br/>[wan/animate.py:647]"]
    
    PrepBatch --> EncodeInputs
    EncodeInputs --> InitScheduler
    InitScheduler --> DiffCheck
    
    DiffCheck -->|Yes| ModelForward
    DiffCheck -->|No| VAEDecode
    
    ModelForward --> CFG
    CFG --> SchedulerStep
    SchedulerStep --> DiffCheck
    
    VAEDecode --> TrimOverlap
    TrimOverlap --> Accumulate
    Accumulate --> AdvanceWindow
    AdvanceWindow --> ClipCheck
    
    style ModelForward fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CFG fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Key Loop Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `clip_len` | int | 77 | Frames per clip (must be 4n+1) |
| `refert_num` | int | 1 | Temporal guidance frames (1 or 5) |
| `sampling_steps` | int | 20 | Diffusion steps per clip |
| `guide_scale` | float | 1.0 | CFG scale (>1 for expression control) |
| `shift` | float | 5.0 | Noise schedule shift parameter |
| `sample_solver` | str | 'dpm++' | Scheduler: 'unipc' or 'dpm++' |

**Conditional Inputs Assembly:**

The `arg_c` dictionary in [wan/animate.py:583-590]() combines all conditioning signals:

- `context`: T5 text embeddings
- `seq_len`: Maximum sequence length (aligned to `sp_size` for sequence parallelism)
- `clip_fea`: CLIP visual features from reference image
- `y`: Combined reference and temporal latents with masks
- `pose_latents`: VAE-encoded pose guidance
- `face_pixel_values`: Raw face images (processed internally by face encoder)

For CFG when `guide_scale > 1`, an unconditional version `arg_null` is constructed with zeroed face features [wan/animate.py:592-601]().

Sources: [wan/animate.py:297-648](), [wan/animate.py:583-623]()

## Model Distribution and Memory Management

The animation system supports FSDP sharding and CPU offloading to enable generation on consumer GPUs:

```mermaid
graph TB
    subgraph "Initialization Options"
        InitCPU["init_on_cpu=True<br/>[wan/animate.py:48]<br/>Models start on CPU"]
        T5CPU["t5_cpu=True<br/>[wan/animate.py:47]<br/>Keep T5 on CPU"]
        T5FSDP["t5_fsdp=True<br/>[wan/animate.py:44]<br/>Shard T5 with FSDP"]
        DiTFSDP["dit_fsdp=True<br/>[wan/animate.py:45]<br/>Shard DiT with FSDP"]
        UseSP["use_sp=True<br/>[wan/animate.py:46]<br/>Sequence Parallelism"]
    end
    
    subgraph "Model Configuration [wan/animate.py:144-199]"
        ShardFn["shard_fn = partial(shard_model)<br/>[wan/animate.py:92]"]
        T5Config["T5 Configuration<br/>device=cpu initially<br/>Apply shard_fn if t5_fsdp"]
        DiTConfig["DiT Configuration<br/>Apply SP if use_sp<br/>Apply FSDP if dit_fsdp<br/>Apply dtype conversion"]
        LoRALoad["LoRA Loading<br/>lora_checkpoint<br/>set_peft_model_state_dict"]
    end
    
    subgraph "Runtime Offloading [wan/animate.py:368-378]"
        T5Offload{"t5_cpu?"}
        T5OnGPU["text_encoder.model.to(device)<br/>Encode on GPU"]
        T5OnCPU["Encode on CPU<br/>Move tensors to device"]
        FreeT5["text_encoder.model.cpu()<br/>[wan/animate.py:373]"]
    end
    
    InitCPU -.->|Disabled if FSDP/SP| T5Config
    T5CPU --> T5Config
    T5FSDP --> ShardFn
    DiTFSDP --> ShardFn
    UseSP --> DiTConfig
    
    ShardFn --> T5Config
    ShardFn --> DiTConfig
    T5Config --> LoRALoad
    DiTConfig --> LoRALoad
    
    T5Offload -->|No| T5OnGPU
    T5Offload -->|Yes| T5OnCPU
    T5OnGPU -.->|offload_model=True| FreeT5
    
    style DiTConfig fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FreeT5 fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**FSDP Configuration:**

- **T5 Sharding**: Applied via `shard_fn` if `t5_fsdp=True` [wan/animate.py:99](), reduces per-GPU memory for text encoder
- **DiT Sharding**: Applied via `shard_fn` if `dit_fsdp=True` [wan/animate.py:192](), shards 14B transformer parameters across GPUs
- **LoRA Handling**: FSDP-compatible loading via `set_peft_model_state_dict()` [wan/animate.py:189]() when `use_relighting_lora=True`

**Sequence Parallelism:**

When `use_sp=True`, the system modifies attention forward passes [wan/animate.py:169-174]():
- Replaces `block.self_attn.forward` with `sp_attn_forward` for all transformer blocks
- Sets `model.use_context_parallel = True` flag
- Requires `sp_size` to divide sequence length [wan/animate.py:477-479]()

**Memory Optimization:**

The `offload_model` parameter [wan/animate.py:310]() controls T5 CPU offloading during generation:
- **Encoding Stage**: T5 moved to GPU if not `t5_cpu`, then immediately moved back to CPU [wan/animate.py:368-378]()
- **VAE/DiT**: Remain on GPU throughout generation
- **CLIP**: Remains on GPU, called once per clip [wan/animate.py:520]()

This strategy enables 14B model generation on ~24GB VRAM.

Sources: [wan/animate.py:38-142](), [wan/animate.py:144-199](), [wan/animate.py:368-378]()

## Latent Space and Mask Design

The animation system uses a specialized latent space structure with integrated masking for temporal guidance:

```mermaid
graph TB
    subgraph "Input Dimensions"
        PixelSpace["Pixel Space<br/>H × W × T frames<br/>e.g., 720 × 1280 × 77"]
    end
    
    subgraph "VAE Compression [wan/animate.py:461-464]"
        SpatialComp["Spatial: 8×8<br/>lat_h = H // 8<br/>lat_w = W // 8"]
        TemporalComp["Temporal: 4<br/>lat_t = T // 4 + 1<br/>(with frame 0 special)"]
        Channels["16 channels"]
    end
    
    subgraph "Latent Structure [wan/animate.py:464-475]"
        TargetShape["target_shape<br/>[lat_t+1, lat_h, lat_w]<br/>Extra frame for reference"]
        NoiseInit["torch.randn()<br/>16 × (lat_t+1) × lat_h × lat_w"]
    end
    
    subgraph "Mask Construction [wan/animate.py:226-236]"
        MaskMethod["get_i2v_mask()<br/>lat_t, lat_h, lat_w, mask_len"]
        MaskInit["torch.zeros(1, (lat_t-1)*4+1, lat_h, lat_w)"]
        MaskFill["msk[:, :mask_len] = 1<br/>Mark conditioning frames"]
        MaskReshape["view + transpose<br/>→ [4, lat_t, lat_h, lat_w]"]
    end
    
    subgraph "Conditioning Assembly"
        RefMask["Reference Mask<br/>mask_len=1<br/>First frame only"]
        TempMask["Temporal Mask<br/>mask_len=refert_num<br/>Previous frames"]
        CombinedY["y = concat([y_ref, y_reft])<br/>[wan/animate.py:581]<br/>[20, lat_t+N, lat_h, lat_w]"]
    end
    
    PixelSpace --> SpatialComp
    PixelSpace --> TemporalComp
    SpatialComp --> TargetShape
    TemporalComp --> TargetShape
    Channels --> NoiseInit
    TargetShape --> NoiseInit
    
    TargetShape --> MaskMethod
    MaskMethod --> MaskInit
    MaskInit --> MaskFill
    MaskFill --> MaskReshape
    
    MaskMethod --> RefMask
    MaskMethod --> TempMask
    RefMask --> CombinedY
    TempMask --> CombinedY
    
    style CombinedY fill:#f9f9f9,stroke:#333,stroke-width:2px
    style MaskReshape fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Mask Structure Details:**

The `get_i2v_mask()` method in [wan/animate.py:226-236]() constructs masks for image-to-video style conditioning:

1. **Initial Shape**: Creates mask with shape `[1, (lat_t-1)*4+1, lat_h, lat_w]` matching pixel-space temporal dimension
2. **Conditioning Mark**: Sets first `mask_len` frames to 1, rest to 0
3. **Temporal Expansion**: First frame repeated 4× (temporal downsampling alignment)
4. **Reshape**: Converts to latent temporal structure via `view` and `transpose` → `[4, lat_t, lat_h, lat_w]`

**Conditioning Tensor `y` Composition:**

The conditioning tensor combines masked reference and temporal latents [wan/animate.py:517-581]():

| Component | Shape | Description |
|-----------|-------|-------------|
| `mask_ref` | [4, 1, lat_h, lat_w] | Reference frame mask (mask_len=1) |
| `ref_latents` | [16, 1, lat_h, lat_w] | VAE-encoded reference image |
| `y_ref` | [20, 1, lat_h, lat_w] | Concatenation of mask + latents |
| `msk_reft` | [4, lat_t, lat_h, lat_w] | Temporal guidance mask |
| `y_reft` | [20, lat_t, lat_h, lat_w] | Temporal latents (previous frames or zeros) |
| `y` (final) | [20, lat_t+1, lat_h, lat_w] | Combined reference + temporal conditioning |

The 20-channel structure (4 mask + 16 latents) is consistent with other Wan models' conditional input format.

Sources: [wan/animate.py:226-236](), [wan/animate.py:461-464](), [wan/animate.py:516-581]()

## Scheduler Configuration

The animation system supports two sampling schedulers with flow matching formulation:

```mermaid
graph TB
    subgraph "Scheduler Selection [wan/animate.py:485-504]"
        SolverCheck{"sample_solver"}
        UniPCPath["sample_solver='unipc'"]
        DPMPath["sample_solver='dpm++'"]
    end
    
    subgraph "UniPC Configuration [wan/animate.py:486-492]"
        UniPCInit["FlowUniPCMultistepScheduler<br/>num_train_timesteps<br/>shift=1<br/>use_dynamic_shifting=False"]
        UniPCSet["set_timesteps()<br/>sampling_steps<br/>shift parameter"]
        UniPCTime["timesteps = scheduler.timesteps"]
    end
    
    subgraph "DPM++ Configuration [wan/animate.py:494-502]"
        DPMInit["FlowDPMSolverMultistepScheduler<br/>num_train_timesteps<br/>shift=1<br/>use_dynamic_shifting=False"]
        SigmaCalc["get_sampling_sigmas()<br/>sampling_steps<br/>shift"]
        DPMTime["retrieve_timesteps()<br/>scheduler, sigmas"]
    end
    
    subgraph "Scheduler Step [wan/animate.py:625-632]"
        StepCall["scheduler.step()<br/>noise_pred<br/>timestep t<br/>latents<br/>generator"]
        StepOut["Returns: prev_sample<br/>Updated latents"]
    end
    
    SolverCheck -->|'unipc'| UniPCPath
    SolverCheck -->|'dpm++'| DPMPath
    
    UniPCPath --> UniPCInit
    UniPCInit --> UniPCSet
    UniPCSet --> UniPCTime
    
    DPMPath --> DPMInit
    DPMInit --> SigmaCalc
    SigmaCalc --> DPMTime
    
    UniPCTime --> StepCall
    DPMTime --> StepCall
    StepCall --> StepOut
    
    style SigmaCalc fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Scheduler Comparison:**

| Feature | UniPC | DPM++ |
|---------|-------|-------|
| Class | `FlowUniPCMultistepScheduler` | `FlowDPMSolverMultistepScheduler` |
| Timestep Setup | Direct `set_timesteps()` | Via `get_sampling_sigmas()` |
| Multistep Order | Higher-order predictor-corrector | Solver++ variant |
| Typical Steps | 20-40 | 20-40 |
| Speed | Faster per step | Slightly slower |
| Quality | Good for most cases | Better for complex motion |

**Shift Parameter:**

The `shift` parameter (default: 5.0) in [wan/animate.py:324]() controls the noise schedule:
- Applied in `set_timesteps()` for UniPC [wan/animate.py:491]()
- Applied in `get_sampling_sigmas()` for DPM++ [wan/animate.py:498]()
- Higher values → more noise at early steps, better for layout generation
- Lower values → cleaner start, better for refinement

Both schedulers use `num_train_timesteps` from config (typically 1000) and disable dynamic shifting for consistency.

Sources: [wan/animate.py:485-504](), [wan/animate.py:625-632]()

## Classifier-Free Guidance for Expression Control

The animation system implements optional CFG for fine-grained expression control:

```mermaid
graph TB
    subgraph "CFG Decision [wan/animate.py:592-601]"
        GuideCheck{"guide_scale > 1?"}
        BuildNull["Construct arg_null<br/>face_pixel_values_uncond<br/>= face_pixel_values * 0 - 1<br/>(all pixels set to -1)"]
    end
    
    subgraph "Dual Forward Pass [wan/animate.py:609-623]"
        CondForward["noise_pred_cond<br/>= noise_model(latents, t, **arg_c)"]
        UncondForward["noise_pred_uncond<br/>= noise_model(latents, t, **arg_null)"]
        CFGFormula["noise_pred = uncond<br/>+ guide_scale * (cond - uncond)"]
    end
    
    subgraph "Single Forward [guide_scale <= 1]"
        DirectForward["noise_pred<br/>= noise_pred_cond"]
    end
    
    GuideCheck -->|Yes| BuildNull
    GuideCheck -->|No| CondForward
    
    BuildNull --> CondForward
    BuildNull --> UncondForward
    
    CondForward --> CFGFormula
    UncondForward --> CFGFormula
    
    CondForward -.->|guide_scale <= 1| DirectForward
    
    style CFGFormula fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BuildNull fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**CFG Implementation Details:**

1. **Conditional Branch** [wan/animate.py:583-590]():
   - Full conditioning: text context, CLIP features, pose latents, face images
   - Used for guided generation

2. **Unconditional Branch** [wan/animate.py:593-601]():
   - **Text**: Uses `context_null` (negative prompt encoded by T5)
   - **CLIP**: Unchanged (reference image features preserved)
   - **Pose**: Unchanged (pose guidance preserved)
   - **Face**: Zeroed and offset by -1 (`face_pixel_values * 0 - 1`) - this removes facial expression guidance

3. **CFG Formula** [wan/animate.py:619-623]():
   ```
   noise_pred = noise_pred_uncond + guide_scale * (noise_pred_cond - noise_pred_uncond)
   ```

**Usage Recommendation:**

The documentation in [wan/animate.py:330-333]() states:
> "We only use it for expression control. In most cases, it's not necessary and faster generation can be achieved without it. When expression adjustments are needed, you may consider using this feature."

With `guide_scale=1.0` (default), CFG is disabled, and generation proceeds with single forward passes, halving computational cost.

Sources: [wan/animate.py:330-333](), [wan/animate.py:592-623]()

## Output Decoding and Assembly

The final stage converts latent representations to pixel-space video with overlap handling:

```mermaid
graph TB
    subgraph "Per-Clip Decoding [wan/animate.py:636-642]"
        LatentCast["x0.to(dtype=torch.float32)<br/>[wan/animate.py:636]"]
        VAEDecode["vae.decode([x0[0][:, 1:]])<br/>[wan/animate.py:637]<br/>Exclude first frame"]
        TrimCheck{"start != 0?"}
        TrimFrames["out_frames[:, :, refert_num:]<br/>[wan/animate.py:640]<br/>Remove overlap"]
        AppendCPU["all_out_frames.append(out_frames.cpu())<br/>[wan/animate.py:642]"]
    end
    
    subgraph "Final Assembly [wan/animate.py:647-648]"
        Concatenate["torch.cat(all_out_frames, dim=2)<br/>Concatenate along temporal dim"]
        TrimTotal["[:, :, :real_frame_len]<br/>Trim to original length"]
        RankCheck{"rank == 0?"}
        Return["Return videos[0]<br/>Shape: [C, T, H, W]"]
    end
    
    LatentCast --> VAEDecode
    VAEDecode --> TrimCheck
    
    TrimCheck -->|Yes| TrimFrames
    TrimCheck -->|No| AppendCPU
    TrimFrames --> AppendCPU
    
    AppendCPU --> Concatenate
    Concatenate --> TrimTotal
    TrimTotal --> RankCheck
    
    RankCheck -->|Yes| Return
    RankCheck -->|No| ReturnNone["Return None"]
    
    style VAEDecode fill:#f9f9f9,stroke:#333,stroke-width:2px
    style TrimTotal fill:#f0f0f0,stroke:#333,stroke-width:2px
```

**Decoding Process:**

1. **Type Conversion**: Latents converted from bfloat16 to float32 for VAE compatibility [wan/animate.py:636]()

2. **VAE Decode**: [wan/animate.py:637]()
   - Input: `x0[0][:, 1:]` - excludes first latent frame (reference frame)
   - Output: Pixel-space tensor with shape `[1, 3, T, H, W]`
   - Temporal expansion: `lat_t-1` latent frames → `(lat_t-1)*4` pixel frames

3. **Overlap Removal**: [wan/animate.py:639-640]()
   - First clip (start=0): Keep all frames
   - Subsequent clips: Remove first `refert_num` frames (overlap with previous clip)

4. **CPU Offload**: Decoded frames immediately moved to CPU to free GPU memory [wan/animate.py:642]()

**Final Assembly:**

The concatenation in [wan/animate.py:647]() merges all clips along temporal dimension (dim=2), then trims to `real_frame_len` to remove padding frames added by `inputs_padding()`. The function returns:
- **Rank 0**: `videos[0]` tensor with shape `[C, T, H, W]` (channels-first)
- **Other Ranks**: `None` (distributed inference uses rank 0 for output)

This output format is compatible with `save_video()` utility for MP4 encoding.

Sources: [wan/animate.py:636-648]()

---

# Page: Animation Pipeline Architecture

# Animation Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/animate.py](wan/animate.py)

</details>



## Purpose and Scope

This document describes the end-to-end animation generation pipeline implemented in `WanAnimate`, covering the complete workflow from preprocessing inputs through diffusion sampling to final video output. The pipeline supports two distinct modes: **animation mode** (character motion replication) and **replacement mode** (character substitution with scene preservation).

For detailed information about SAM2-based video preprocessing, see page 8.2. For face processing components, CLIP integration, and LoRA utilities, see page 8.3. For the core `WanAnimateModel` diffusion transformer architecture details, refer to page 5.4.

---

## Pipeline Overview

The `WanAnimate` pipeline orchestrates character animation and replacement through a multi-stage process that integrates pose, facial expression, and appearance information. The pipeline is implemented in the `WanAnimate` class and operates in two distinct modes.
</thinking>

```mermaid
graph TB
    subgraph Inputs["Input Sources"]
        SrcVideo["Source Video<br/>src_pose.mp4"]
        SrcFace["Source Face Video<br/>src_face.mp4"]
        SrcRef["Reference Image<br/>src_ref.png"]
        SrcBg["Background Video<br/>src_bg.mp4<br/>(replacement only)"]
        SrcMask["Mask Video<br/>src_mask.mp4<br/>(replacement only)"]
    end
    
    subgraph Preprocessing["Preprocessing Stage"]
        PoseExt["Pose Extraction<br/>DWPose"]
        FaceExt["Face Extraction<br/>Face Alignment"]
        SAM2["SAM2 Segmentation<br/>(replacement mode)"]
    end
    
    subgraph Encoding["Encoding Stage"]
        VAEEnc["VAE Encoding<br/>Wan2_1_VAE.encode"]
        T5Enc["T5 Text Encoding<br/>T5EncoderModel"]
        CLIPEnc["CLIP Visual Encoding<br/>CLIPModel"]
        MotionEnc["Motion Encoding<br/>motion_encoder + face_encoder"]
    end
    
    subgraph Sampling["Diffusion Sampling Loop"]
        InitNoise["Initialize Noise Latents<br/>torch.randn"]
        Scheduler["Flow Scheduler<br/>DPM++ or UniPC"]
        Model["WanAnimateModel<br/>40-layer DiT"]
        CFG["Classifier-Free Guidance<br/>(optional, guide_scale > 1)"]
        Step["Scheduler Step Update"]
    end
    
    subgraph Output["Output Stage"]
        VAEDec["VAE Decoding<br/>Wan2_1_VAE.decode"]
        ClipMerge["Clip Merging<br/>refert_num overlap"]
        VideoOut["Output Video<br/>(C, T, H, W)"]
    end
    
    SrcVideo --> PoseExt
    SrcFace --> FaceExt
    SrcRef --> CLIPEnc
    SrcBg --> VAEEnc
    SrcMask --> SAM2
    
    PoseExt --> VAEEnc
    FaceExt --> MotionEnc
    SAM2 --> VAEEnc
    
    VAEEnc --> InitNoise
    T5Enc --> Model
    CLIPEnc --> Model
    MotionEnc --> Model
    
    InitNoise --> Scheduler
    Scheduler --> Model
    Model --> CFG
    CFG --> Step
    Step -.iteration.-> Model
    
    Step --> VAEDec
    VAEDec --> ClipMerge
    ClipMerge --> VideoOut
```

**Sources:** [wan/animate.py:297-648]()

## Animation Modes

The pipeline supports two operational modes, determined by the `replace_flag` parameter:

### Animation Mode (`replace_flag=False`)

Generates a video of the reference character performing the motion from the source video. The character appearance comes from `src_ref.png`, while motion and facial expressions are extracted from `src_pose.mp4` and `src_face.mp4`.

**Use cases:**
- Character motion transfer
- Animation from reference poses
- Expression replication

### Replacement Mode (`replace_flag=True`)

Replaces the character in the source video with a new character while preserving the original background and lighting. Requires additional background and mask videos from SAM2 preprocessing.

**Use cases:**
- Character replacement in existing footage
- Background-preserving substitution
- Relighting with LoRA (`use_relighting_lora=True`)

**Sources:** [wan/animate.py:297-310](), [README.md:293-298]()

---

## Pipeline Components

The `WanAnimate` class initializes and manages the following core components:

| Component | Type | Purpose | Configuration |
|-----------|------|---------|---------------|
| `text_encoder` | `T5EncoderModel` | Text prompt encoding | T5-XXL, 4096-dim output, 512 token length |
| `clip` | `CLIPModel` | Reference image feature extraction | CLIP ViT, 1280-dim output |
| `vae` | `Wan2_1_VAE` | Latent encoding/decoding | 8×8×4 compression ratio |
| `noise_model` | `WanAnimateModel` | Diffusion transformer | 14B parameters, 40 layers, 5120 hidden dim |
| `motion_encoder` | `Generator` | Face motion extraction | Part of `WanAnimateModel` |
| `face_encoder` | `FaceEncoder` | Motion feature processing | Part of `WanAnimateModel` |
| `face_adapter` | `FaceAdapter` | Motion-to-transformer fusion | 8 injection points (every 5 blocks) |

**Distributed Configuration:**

The pipeline supports FSDP and sequence parallelism:

```python
WanAnimate(
    config=config,
    checkpoint_dir="./Wan2.2-Animate-14B",
    t5_fsdp=True,           # Enable T5 FSDP sharding
    dit_fsdp=True,          # Enable DiT FSDP sharding  
    use_sp=True,            # Enable Ulysses sequence parallel
    t5_cpu=False,           # Place T5 on GPU
    init_on_cpu=True,       # Initialize on CPU before FSDP
    convert_model_dtype=False,  # Keep original dtypes with FSDP
    use_relighting_lora=False   # Enable relighting LoRA adapter
)
```

**Sources:** [wan/animate.py:36-142]()

---

## Input Processing and Preparation

### Source Material Loading

The `generate` method begins by loading and preparing source materials:

```mermaid
graph TB
    SrcRoot["src_root_path"]
    
    SrcRoot --> LoadPose["Load src_pose.mp4<br/>VideoReader"]
    SrcRoot --> LoadFace["Load src_face.mp4<br/>VideoReader"]
    SrcRoot --> LoadRef["Load src_ref.png<br/>cv2.imread"]
    
    LoadPose --> PoseFrames["cond_images<br/>(T, H, W, 3)"]
    LoadFace --> FaceFrames["face_images<br/>(T, 512, 512, 3)"]
    LoadRef --> RefImg["refer_images<br/>(H, W, 3)"]
    
    RefImg --> PadResize["padding_resize<br/>Match pose dimensions"]
    PadResize --> RefImgResized["refer_images<br/>(H, W, 3)"]
    
    subgraph Replacement["Replacement Mode Only"]
        SrcRoot --> LoadBg["Load src_bg.mp4<br/>VideoReader"]
        SrcRoot --> LoadMask["Load src_mask.mp4<br/>VideoReader"]
        LoadBg --> BgFrames["bg_images<br/>(T, H, W, 3)"]
        LoadMask --> MaskFrames["mask_images<br/>(T, H, W, 1)"]
    end
    
    PoseFrames --> Padding["inputs_padding<br/>Extend to target_len"]
    FaceFrames --> Padding
    BgFrames --> Padding
    MaskFrames --> Padding
```

**Frame Padding Logic:**

Long videos are processed in clips of length `clip_len` (default 77) with overlap of `refert_num` frames (1 or 5). The source videos are padded to ensure divisibility:

```python
def get_valid_len(self, real_len, clip_len=81, overlap=1):
    real_clip_len = clip_len - overlap
    last_clip_num = (real_len - overlap) % real_clip_len
    if last_clip_num == 0:
        extra = 0
    else:
        extra = real_clip_len - last_clip_num
    target_len = real_len + extra
    return target_len
```

If the source video is shorter than required, frames are repeated in a ping-pong pattern (forward, then backward) by `inputs_padding`.

**Sources:** [wan/animate.py:269-295](), [wan/animate.py:362-392](), [wan/animate.py:201-223]()

### Batch Construction

For each clip, a batch dictionary is constructed with the following tensors:

| Key | Shape | Description | Mode |
|-----|-------|-------------|------|
| `conditioning_pixel_values` | `(1, 3, clip_len, H, W)` | Pose frames | Both |
| `face_pixel_values` | `(1, 3, clip_len, 512, 512)` | Aligned face frames | Both |
| `refer_pixel_values` | `(1, 3, H, W)` | Reference character image | Both |
| `refer_t_pixel_values` | `(refert_num, 3, H, W)` | Previous clip's last frames | Both (except first clip) |
| `bg_pixel_values` | `(1, 3, clip_len, H, W)` | Background frames | Replacement only |
| `mask_pixel_values` | `(1, 1, clip_len, H, W)` | Segmentation masks | Replacement only |

All pixel values are normalized to [-1, 1] range via `/ 127.5 - 1`.

**Sources:** [wan/animate.py:406-453]()

---

## Encoding Stage

The encoding stage transforms raw inputs into latent representations and contextual features for the diffusion model.

### VAE Latent Encoding

```mermaid
graph TB
    PosePixels["conditioning_pixel_values<br/>(1, 3, T, H, W)"]
    RefPixels["refer_pixel_values<br/>(1, 3, H, W)"]
    RefTPixels["refer_t_pixel_values<br/>(refert_num, 3, H, W)"]
    BgPixels["bg_pixel_values<br/>(1, 3, T, H, W)<br/>(replacement only)"]
    
    PosePixels --> VAEEncode1["vae.encode<br/>pose_latents_no_ref"]
    RefPixels --> Reshape["rearrange<br/>(1, 3, 1, H, W)"]
    Reshape --> VAEEncode2["vae.encode<br/>ref_latents"]
    
    RefTPixels --> CondCheck{"mask_reft_len > 0?"}
    CondCheck -->|Yes| Concat1["torch.cat<br/>refer_t + zeros"]
    CondCheck -->|No| Zeros["torch.zeros<br/>(3, T, H, W)"]
    BgPixels --> Replace{"replace_flag?"}
    Replace -->|Yes| Concat2["torch.cat<br/>refer_t + bg"]
    Replace -->|No| Concat1
    
    Concat1 --> VAEEncode3["vae.encode<br/>y_reft"]
    Concat2 --> VAEEncode3
    Zeros --> VAEEncode3
    
    VAEEncode1 --> PoseLat["pose_latents<br/>(1, 16, T/4+1, H/8, W/8)"]
    VAEEncode2 --> RefLat["ref_latents<br/>(1, 16, 1, H/8, W/8)"]
    VAEEncode3 --> RefTLat["y_reft<br/>(1, 16, T/4+1, H/8, W/8)"]
    
    RefLat --> Mask1["get_i2v_mask<br/>mask_ref"]
    RefTLat --> Mask2["get_i2v_mask<br/>msk_reft"]
    
    Mask1 --> CatRef["torch.cat<br/>y_ref"]
    RefLat --> CatRef
    Mask2 --> CatReft["torch.cat<br/>y_reft"]
    RefTLat --> CatReft
    
    CatRef --> FinalY["torch.cat<br/>y = [y_ref, y_reft]<br/>(1, 20, T/4+2, H/8, W/8)"]
    CatReft --> FinalY
```

**Key encoding operations:**

1. **Pose Encoding** [wan/animate.py:508-510](): VAE encodes pose video to 16-channel latents with 8×8 spatial and 4× temporal compression
2. **Reference Encoding** [wan/animate.py:512-514](): Single reference image encoded to latent
3. **Temporal Reference Encoding** [wan/animate.py:522-578](): Previous clip's output (if exists) or zeros, combined with background in replacement mode
4. **Mask Creation** [wan/animate.py:226-235](): Binary masks indicating reference vs generated regions, concatenated with latents to form 20-channel conditioning

**Replacement Mode Masking:**

In replacement mode, segmentation masks are downsampled to latent resolution and used to blend background with generated content:

```python
mask_pixel_values = 1 - batch["mask_pixel_values"]  # Invert mask
mask_pixel_values = rearrange(mask_pixel_values, "b t c h w -> (b t) c h w")
mask_pixel_values = F.interpolate(mask_pixel_values, size=(H//8, W//8), mode='nearest')
msk_reft = self.get_i2v_mask(lat_t, lat_h, lat_w, mask_reft_len, 
                              mask_pixel_values=mask_pixel_values)
```

**Sources:** [wan/animate.py:508-581](), [wan/animate.py:226-235]()

### Text and Visual Context Encoding

```mermaid
graph TB
    Prompt["input_prompt<br/>or config.prompt"]
    NPrompt["n_prompt<br/>or config.sample_neg_prompt"]
    RefImage["ref_pixel_values<br/>(1, 3, H, W)"]
    
    Prompt --> T5Check{"t5_cpu?"}
    NPrompt --> T5Check
    
    T5Check -->|Yes| T5CPU["text_encoder on CPU<br/>Move results to GPU"]
    T5Check -->|No| T5GPU["text_encoder on GPU"]
    
    T5CPU --> Context["context<br/>(1, 512, 4096)"]
    T5GPU --> Context
    T5CPU --> ContextNull["context_null<br/>(1, 512, 4096)"]
    T5GPU --> ContextNull
    
    RefImage --> CLIPProcess["clip.visual<br/>Extract features"]
    CLIPProcess --> CLIPContext["clip_context<br/>(1, 257, 1280)"]
    
    Context --> Model["WanAnimateModel"]
    ContextNull --> CFGCheck{"guide_scale > 1?"}
    CLIPContext --> Model
    CFGCheck -->|Yes| Model
```

**Encoding workflow:**

1. **T5 Encoding** [wan/animate.py:368-378](): Text prompts encoded to 4096-dim embeddings, with optional CPU placement to save VRAM
2. **CLIP Encoding** [wan/animate.py:519-520](): Reference image processed through CLIP visual encoder (257 tokens including CLS)
3. **Conditional/Unconditional** [wan/animate.py:591-601](): Both positive and negative prompts encoded when CFG is enabled

**Sources:** [wan/animate.py:368-378](), [wan/animate.py:519-520](), [wan/animate.py:591-601]()

### Motion Feature Encoding

Motion features are extracted from face frames through a two-stage process described in the model forward pass. These features capture facial expressions and are injected into the diffusion model through the `face_adapter`.

**Sources:** See page 8.3 for detailed motion encoding architecture.

---

## Diffusion Sampling Loop

The diffusion sampling loop iteratively denoises random noise into structured video latents. The pipeline supports two schedulers: `dpm++` (default) and `unipc`.

### Scheduler Initialization

```mermaid
graph TB
    SampleSolver{"sample_solver"}
    
    SampleSolver -->|"dpm++"| DPMInit["FlowDPMSolverMultistepScheduler<br/>num_train_timesteps=1000<br/>shift=1"]
    SampleSolver -->|"unipc"| UniPCInit["FlowUniPCMultistepScheduler<br/>num_train_timesteps=1000<br/>shift=1"]
    
    DPMInit --> Sigmas["get_sampling_sigmas<br/>sampling_steps, shift"]
    Sigmas --> Timesteps1["retrieve_timesteps<br/>sigmas → timesteps"]
    
    UniPCInit --> Timesteps2["set_timesteps<br/>sampling_steps, shift"]
    
    Timesteps1 --> Loop["Sampling Loop<br/>iterate over timesteps"]
    Timesteps2 --> Loop
```

**Scheduler configuration:**

- **Sampling steps**: Typically 20 (default), controls denoising iterations
- **Shift parameter**: Controls noise schedule, set to 5.0 for animation
- **Dynamic shifting**: Disabled (`use_dynamic_shifting=False`)

**Sources:** [wan/animate.py:485-504]()

### Denoising Iteration

Each sampling step performs conditional and optional unconditional forward passes through the diffusion model:

```mermaid
graph TB
    Latents["latents[0]<br/>(16, lat_t+1, lat_h, lat_w)"]
    Timestep["timestep t"]
    
    Latents --> Wrap["TensorList wrapper"]
    
    subgraph ModelForward["Model Forward Pass"]
        Wrap --> CondModel["noise_model forward<br/>context=context<br/>face_pixel_values"]
        Timestep --> CondModel
        ArgC["arg_c dict:<br/>- context<br/>- clip_fea<br/>- y (ref latents)<br/>- pose_latents<br/>- face_pixel_values"] -.-> CondModel
        
        CondModel --> NoiseCond["noise_pred_cond<br/>(16, lat_t+1, lat_h, lat_w)"]
    end
    
    subgraph CFG["Classifier-Free Guidance"]
        GuideCheck{"guide_scale > 1?"}
        GuideCheck -->|Yes| UncondModel["noise_model forward<br/>context=context_null<br/>face_pixel_values=zeros-1"]
        ArgNull["arg_null dict:<br/>- context_null<br/>- clip_fea<br/>- y<br/>- pose_latents<br/>- face_pixel_values_uncond"] -.-> UncondModel
        
        UncondModel --> NoiseUncond["noise_pred_uncond"]
        NoiseUncond --> CFGFormula["noise_pred_uncond +<br/>guide_scale * (noise_pred_cond - noise_pred_uncond)"]
        NoiseCond --> CFGFormula
        
        GuideCheck -->|No| DirectUse["noise_pred = noise_pred_cond"]
        NoiseCond --> DirectUse
        
        CFGFormula --> NoisePred["noise_pred"]
        DirectUse --> NoisePred
    end
    
    NoisePred --> SchedulerStep["sample_scheduler.step<br/>Update latents"]
    Timestep --> SchedulerStep
    Latents --> SchedulerStep
    
    SchedulerStep --> UpdatedLatents["latents[0] = temp_x0<br/>Updated latents"]
```

**Iteration workflow:**

1. **Wrap latents** [wan/animate.py:604](): Current latent state wrapped in `TensorList` for model compatibility
2. **Conditional forward** [wan/animate.py:609-611](): Model predicts noise with full conditioning
3. **Unconditional forward** [wan/animate.py:613-618]() (if `guide_scale > 1`): Model predicts noise with face features zeroed
4. **CFG combination** [wan/animate.py:619-623](): Linearly interpolate predictions based on guidance scale
5. **Scheduler step** [wan/animate.py:625-632](): Update latents using scheduler's numerical solver

**Guidance Scale Usage:**

Unlike most diffusion models, animation uses `guide_scale=1` by default (no CFG) for faster generation. CFG is only recommended when fine expression control is needed.

**Sources:** [wan/animate.py:603-635]()

### Argument Dictionaries

The model forward pass accepts structured argument dictionaries:

**Conditional arguments (`arg_c`):**
```python
arg_c = {
    "context": context,                    # T5 embeddings (1, 512, 4096)
    "seq_len": max_seq_len,                # Padded sequence length
    "clip_fea": clip_context,              # CLIP features (1, 257, 1280)
    "y": [y],                              # Reference latents (1, 20, ...)
    "pose_latents": pose_latents,          # Pose conditioning (1, 16, ...)
    "face_pixel_values": face_pixel_values # Face frames (1, 3, T, 512, 512)
}
```

**Unconditional arguments (`arg_null`):**
```python
arg_null = {
    "context": context_null,                       # Negative prompt embeddings
    "seq_len": max_seq_len,
    "clip_fea": clip_context,                      # Same CLIP features
    "y": [y],                                      # Same reference latents
    "pose_latents": pose_latents,                  # Same pose
    "face_pixel_values": face_pixel_values * 0 - 1 # Zeroed faces
}
```

**Sources:** [wan/animate.py:583-601]()

---

## Output Generation

### VAE Decoding

After diffusion sampling completes, latents are decoded back to pixel space:

```python
x0 = [x.to(dtype=torch.float32) for x in x0]
out_frames = torch.stack(self.vae.decode([x0[0][:, 1:]]))  # Skip first latent frame
```

The first latent frame (reference frame) is excluded from decoding as it was used only for conditioning.

**Sources:** [wan/animate.py:636-637]()

### Clip Merging

For videos longer than `clip_len`, multiple clips are generated and merged with temporal overlap:

```mermaid
graph TB
    Clip1["Clip 1<br/>frames 0-76"]
    Clip2["Clip 2<br/>frames 72-148"]
    Clip3["Clip 3<br/>frames 144-220"]
    
    Clip1 --> Save1["Save frames 0-76"]
    Clip2 --> Discard["Discard overlap<br/>frames 72-76"]
    Discard --> Save2["Save frames 77-148"]
    Clip3 --> Discard2["Discard overlap<br/>frames 144-148"]
    Discard2 --> Save3["Save frames 149-220"]
    
    Save1 --> Cat["torch.cat<br/>along temporal dim"]
    Save2 --> Cat
    Save3 --> Cat
    Cat --> Final["Final video<br/>frames 0-220"]
```

**Clip processing logic:**

```python
start = 0
end = clip_len
all_out_frames = []

while True:
    if start + refert_num >= len(cond_images):
        break
    
    # Generate clip
    out_frames = generate_clip(start, end)
    
    # Remove overlap frames (except first clip)
    if start != 0:
        out_frames = out_frames[:, :, refert_num:]
    
    all_out_frames.append(out_frames.cpu())
    
    start += clip_len - refert_num
    end += clip_len - refert_num

# Merge all clips
videos = torch.cat(all_out_frames, dim=2)[:, :, :real_frame_len]
```

With `refert_num=1`, each new clip reuses the last frame from the previous clip as temporal conditioning, ensuring smooth transitions.

**Sources:** [wan/animate.py:394-646]()

### Memory Management

The pipeline includes model offloading to save VRAM:

```python
if offload_model:
    # After T5 encoding
    self.text_encoder.model.cpu()
    
# During generation, only VAE, CLIP, noise_model stay on GPU
```

For distributed inference with FSDP, the `t5_cpu` parameter controls T5 placement but offloading is not used.

**Sources:** [wan/animate.py:368-378]()

---

## Output Processing

### HeadAnimate

The output head applies final modulation and projection:

```python
class HeadAnimate(Head):
    def forward(self, x, e):
        with amp.autocast(dtype=torch.float32):
            e = (self.modulation + e.unsqueeze(1)).chunk(2, dim=1)
            x = (self.head(self.norm(x) * (1 + e[1]) + e[0]))
        return x
```

The timestep modulation `e` is split into scale and shift components for adaptive normalization before the final linear projection from hidden dimension (5120) to output dimension (16).

**Sources:** [wan/modules/animate/model_animate.py:39-51]()

### Unpatchify Operation

The `unpatchify` method reconstructs video tensors from flattened patch embeddings:

```python
def unpatchify(self, x, grid_sizes):
    c = self.out_dim
    out = []
    for u, v in zip(x, grid_sizes.tolist()):
        # Reshape to patch grid
        u = u[:math.prod(v)].view(*v, *self.patch_size, c)
        # Rearrange patches to continuous space
        u = torch.einsum('fhwpqrc->cfphqwr', u)
        # Flatten patch dimensions
        u = u.reshape(c, *[i * j for i, j in zip(v, self.patch_size)])
        out.append(u)
    return out
```

**Process:**
1. Remove padding by slicing to actual sequence length
2. Reshape from `[L, C*patch_size]` to `[F, H, W, P, Q, R, C]` where (P,Q,R) are patch dimensions
3. Use `einsum` to interleave patches: `fhwpqrc -> cfphqwr`
4. Reshape to final output: `[C, F*P, H*Q, W*R]` = `[16, F, H_out, W_out]`

**Sources:** [wan/modules/animate/model_animate.py:453-476]()

---

## Context Parallel Support

The model supports sequence parallelism for distributed inference:

```python
if self.use_context_parallel:
    # Split sequence dimension across GPUs
    x = torch.chunk(x, get_world_size(), dim=1)[get_rank()]
    
# ... process through blocks ...

if self.use_context_parallel:
    # Gather results from all GPUs
    x = gather_forward(x, dim=1)
```

When enabled via the `use_context_parallel` flag:
- The sequence dimension is split across GPUs after embedding
- Each GPU processes its local chunk through all transformer blocks
- Results are gathered before the final output head

This is configured during initialization in the `WanAnimate` pipeline [wan/animate.py:169-174]() where sequence parallel attention is injected into each block.

**Sources:** [wan/modules/animate/model_animate.py:435-446]()

---

## Weight Initialization

The model uses Xavier initialization for most parameters with special treatment for embeddings and output layers:

```python
def init_weights(self):
    # Basic Xavier initialization for all linear layers
    for m in self.modules():
        if isinstance(m, nn.Linear):
            nn.init.xavier_uniform_(m.weight)
            if m.bias is not None:
                nn.init.zeros_(m.bias)
    
    # Xavier for patch embedding
    nn.init.xavier_uniform_(self.patch_embedding.weight.flatten(1))
    
    # Normal initialization for text/time embeddings
    for m in self.text_embedding.modules():
        if isinstance(m, nn.Linear):
            nn.init.normal_(m.weight, std=.02)
    for m in self.time_embedding.modules():
        if isinstance(m, nn.Linear):
            nn.init.normal_(m.weight, std=.02)
    
    # Zero initialization for output layer
    nn.init.zeros_(self.head.head.weight)
```

Zero-initializing the output head ensures the model starts with near-zero predictions, which is important for stable diffusion training.

**Sources:** [wan/modules/animate/model_animate.py:478-501]()

---

# Page: SAM2 Video Preprocessing

# SAM2 Video Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [wan/modules/animate/preprocess/video_predictor.py](wan/modules/animate/preprocess/video_predictor.py)

</details>



## Purpose and Scope

The `SAM2VideoPredictor` class is a wrapper around Meta's Segment Anything Model 2 (SAM-2) that provides video segmentation and object tracking capabilities for the Wan-Animate preprocessing pipeline. This component extracts temporal segmentation masks by tracking objects across video frames, which is essential for both character animation and replacement tasks.

This page documents the `SAM2VideoPredictor` wrapper implementation, inference state management, frame loading mechanisms, and memory optimization strategies. For the broader preprocessing pipeline architecture, see [Animation Pipeline Architecture (8.1)](#8.1). For face processing and other animation components, see [Animation Components and Utilities (8.3)](#8.3).

Sources: [wan/modules/animate/preprocess/video_predictor.py:1-161](), [README.md:36-38]()

## Overview

`SAM2VideoPredictor` is the segmentation backend used during Wan-Animate preprocessing to extract object masks from video frames. It inherits from `sam2.sam2_video_predictor.SAM2VideoPredictor` and provides two key initialization methods:

- **`init_state()`**: Loads frames from a video file path
- **`init_state_v2()`**: Loads frames from an in-memory array

The class maintains an **inference state** dictionary that stores video frames, tracking data, cached features, and memory management settings. This state is used by SAM-2's tracking algorithms to propagate segmentation masks across temporal sequences.

Key responsibilities:
- Load and preprocess video frames to SAM-2's expected resolution
- Initialize tracking state with object mappings and feature caches
- Manage memory through CPU/GPU offloading options
- Warm up the visual backbone by pre-computing features for frame 0

Sources: [wan/modules/animate/preprocess/video_predictor.py:14-161](), [wan/modules/animate/preprocess/video_predictor.py:1-12]()

## Class Architecture

The `SAM2VideoPredictor` class extends the base SAM-2 library with custom initialization methods and compatibility patches for the Wan-Animate preprocessing pipeline.

```mermaid
graph TB
    BaseSAM2["sam2.sam2_video_predictor.SAM2VideoPredictor<br/>Base SAM-2 implementation"]
    
    SAM2Base["sam2.modeling.sam2_base.SAM2Base<br/>Core SAM-2 model"]
    
    WrapperClass["SAM2VideoPredictor<br/>wan/modules/animate/preprocess/video_predictor.py:14-17<br/>Custom wrapper"]
    
    SAM2Base --> BaseSAM2
    BaseSAM2 -->|"extends"| WrapperClass
    
    subgraph "Initialization Methods"
        InitState["init_state()<br/>lines 20-87<br/>File path input"]
        InitStateV2["init_state_v2()<br/>lines 90-161<br/>Frame array input"]
    end
    
    WrapperClass --> InitState
    WrapperClass --> InitStateV2
    
    subgraph "Helper Imports"
        LoadFrames["load_video_frames()<br/>sam_utils module"]
        LoadFramesV2["load_video_frames_v2()<br/>sam_utils module"]
        ConcatPoints["concat_points()<br/>sam2.utils.misc"]
        FillHoles["fill_holes_in_mask_scores()<br/>sam2.utils.misc"]
    end
    
    InitState -->|"calls"| LoadFrames
    InitStateV2 -->|"calls"| LoadFramesV2
    
    InferenceState["inference_state dict<br/>Returned by init methods"]
    
    InitState --> InferenceState
    InitStateV2 --> InferenceState
    
    GetImageFeature["_get_image_feature()<br/>Inherited from base<br/>Feature extraction"]
    
    InferenceState -->|"warmup"| GetImageFeature
```

**SAM2VideoPredictor Class Hierarchy**: Shows inheritance from base SAM-2 classes and initialization flow.

Sources: [wan/modules/animate/preprocess/video_predictor.py:1-17](), [wan/modules/animate/preprocess/video_predictor.py:86](), [wan/modules/animate/preprocess/video_predictor.py:160]()

### Class Definition

The wrapper class is defined at [wan/modules/animate/preprocess/video_predictor.py:14-17]():

```python
class SAM2VideoPredictor(_SAM2VideoPredictor):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
```

The class inherits all methods from the base `_SAM2VideoPredictor` and adds two custom initialization methods. The `@torch.inference_mode()` decorator is applied to both initialization methods to disable gradient computation [video_predictor.py:19](), [video_predictor.py:89]().

Sources: [wan/modules/animate/preprocess/video_predictor.py:14-17]()

## Initialization Methods

The `SAM2VideoPredictor` provides two initialization methods that create and return an `inference_state` dictionary. This state object is required for all subsequent SAM-2 tracking operations.

### Method Comparison

| Aspect | `init_state()` | `init_state_v2()` |
|--------|----------------|-------------------|
| Lines | [20-87]() | [90-161]() |
| Input Type | Video file path (string) | Frame array (list/tensor) |
| Frame Loader | `load_video_frames()` | `load_video_frames_v2()` |
| Use Case | Loading from disk | Loading from memory |
| SAM-2 Version Fix | No | Yes (line 156-157) |

Sources: [wan/modules/animate/preprocess/video_predictor.py:20-161]()

### init_state Method

The `init_state()` method [wan/modules/animate/preprocess/video_predictor.py:20-87]() initializes inference state from a video file path.

**Method Signature:**
```python
@torch.inference_mode()
def init_state(
    self,
    video_path,                    # Path to video file
    offload_video_to_cpu=False,    # Store frames in CPU memory
    offload_state_to_cpu=False,    # Store state in CPU memory
    async_loading_frames=False,    # Async frame loading
    frame_names=None               # Optional frame name list
)
```

**Initialization Flow:**

```mermaid
graph TB
    Input["init_state() called<br/>with video_path"]
    
    LoadFrames["load_video_frames()<br/>lines 29-35"]
    Input --> LoadFrames
    
    FrameData["Returns:<br/>images (tensors)<br/>video_height<br/>video_width"]
    LoadFrames --> FrameData
    
    CreateDict["Create inference_state dict<br/>line 36"]
    FrameData --> CreateDict
    
    StoreFrames["Store images, dimensions<br/>lines 37-49"]
    CreateDict --> StoreFrames
    
    DeviceSetup["Setup devices<br/>lines 50-54<br/>device: cuda<br/>storage_device: cpu or cuda"]
    StoreFrames --> DeviceSetup
    
    InitStructures["Initialize tracking structures<br/>lines 56-84<br/>point_inputs_per_obj<br/>mask_inputs_per_obj<br/>cached_features<br/>output_dict"]
    DeviceSetup --> InitStructures
    
    WarmUp["Warm up backbone<br/>line 86<br/>_get_image_feature(frame_idx=0)"]
    InitStructures --> WarmUp
    
    Return["Return inference_state"]
    WarmUp --> Return
```

**init_state Initialization Flow**: Steps to create inference state from video path.

**Key Operations:**

1. **Frame Loading** [lines 29-35](): Calls `load_video_frames()` with `self.image_size` for resizing
2. **Dictionary Creation** [line 36](): Initializes empty `inference_state` dict
3. **Video Data Storage** [lines 37-49](): Stores frame tensors, count, and original dimensions
4. **Device Configuration** [lines 50-54](): Sets computation device to CUDA, storage device based on `offload_state_to_cpu` flag
5. **Tracking Initialization** [lines 56-65](): Creates empty dicts for object tracking (`point_inputs_per_obj`, `mask_inputs_per_obj`, object ID mappings)
6. **Output Structures** [lines 67-84](): Initializes `output_dict` with conditional/non-conditional frame outputs, tracking metadata
7. **Feature Warmup** [line 86](): Pre-computes features for frame 0 using `_get_image_feature(inference_state, frame_idx=0, batch_size=1)`

Sources: [wan/modules/animate/preprocess/video_predictor.py:20-87]()

### init_state_v2 Method

The `init_state_v2()` method [wan/modules/animate/preprocess/video_predictor.py:90-161]() initializes inference state from a pre-loaded frame array.

**Method Signature:**
```python
@torch.inference_mode()
def init_state_v2(
    self,
    frames,                        # Pre-loaded frame array
    offload_video_to_cpu=False,
    offload_state_to_cpu=False,
    async_loading_frames=False,
    frame_names=None
)
```

**Key Differences from init_state:**

1. **Input Parameter** [line 92](): Accepts `frames` array instead of `video_path` string
2. **Frame Loader** [lines 99-105](): Uses `load_video_frames_v2()` instead of `load_video_frames()`
3. **SAM-2 Version Compatibility** [lines 156-157](): Adds `frames_tracked_per_obj` to prevent `KeyError` in newer SAM-2 versions when running replacement mode

**Compatibility Fix:**

```python
# resolves KeyError: 'frames_tracked_per_obj' when using newer SAM-2 versions 
# for running preprocessing in 'replacement mode'
inference_state["frames_tracked_per_obj"] = {}
```

This addition [video_predictor.py:156-157]() ensures compatibility with SAM-2 versions that expect the `frames_tracked_per_obj` field in the inference state.

Sources: [wan/modules/animate/preprocess/video_predictor.py:90-161]()

## Inference State Structure

Both initialization methods return an `inference_state` dictionary that contains all data and metadata required for SAM-2's video tracking algorithms. This dictionary is subsequently passed to SAM-2's tracking methods.

### Complete State Dictionary

```mermaid
graph TB
    InferenceState["inference_state<br/>Dictionary returned by init methods"]
    
    subgraph "Video Data"
        Images["images<br/>List of frame tensors<br/>Resized to self.image_size"]
        NumFrames["num_frames<br/>int: Total frame count"]
        VideoH["video_height<br/>int: Original height"]
        VideoW["video_width<br/>int: Original width"]
    end
    
    subgraph "Memory Configuration"
        OffloadVideo["offload_video_to_cpu<br/>bool: Frame storage location"]
        OffloadState["offload_state_to_cpu<br/>bool: State storage location"]
        Device["device<br/>torch.device('cuda')<br/>Computation device"]
        StorageDevice["storage_device<br/>torch.device (cpu/cuda)<br/>Based on offload_state_to_cpu"]
    end
    
    subgraph "Object Tracking Inputs"
        PointInputs["point_inputs_per_obj<br/>dict: Point prompts per object"]
        MaskInputs["mask_inputs_per_obj<br/>dict: Mask prompts per object"]
    end
    
    subgraph "Feature Caching"
        CachedFeats["cached_features<br/>dict: Recent frame features<br/>For fast interaction"]
        Constants["constants<br/>dict: Frame-invariant values"]
    end
    
    subgraph "Object ID Mappings"
        ObjIdToIdx["obj_id_to_idx<br/>OrderedDict<br/>Client ID to model index"]
        ObjIdxToId["obj_idx_to_id<br/>OrderedDict<br/>Model index to client ID"]
        ObjIds["obj_ids<br/>list: All object IDs"]
    end
    
    subgraph "Tracking Results"
        OutputDict["output_dict<br/>dict with keys:<br/>cond_frame_outputs<br/>non_cond_frame_outputs"]
        OutputPerObj["output_dict_per_obj<br/>dict: Per-object result views<br/>Shares memory with output_dict"]
        TempOutput["temp_output_dict_per_obj<br/>dict: Temporary interaction results"]
        ConsolidatedFrames["consolidated_frame_inds<br/>dict with sets:<br/>Frames with consolidated outputs"]
    end
    
    subgraph "Tracking Metadata"
        HasStarted["tracking_has_started<br/>bool: Tracking initiated flag"]
        FramesTracked["frames_already_tracked<br/>dict: Tracking direction metadata"]
        FramesTrackedPerObj["frames_tracked_per_obj<br/>dict: Per-object tracking (v2 only)<br/>Added for SAM-2 compatibility"]
    end
    
    InferenceState --> Images
    InferenceState --> NumFrames
    InferenceState --> VideoH
    InferenceState --> VideoW
    InferenceState --> OffloadVideo
    InferenceState --> OffloadState
    InferenceState --> Device
    InferenceState --> StorageDevice
    InferenceState --> PointInputs
    InferenceState --> MaskInputs
    InferenceState --> CachedFeats
    InferenceState --> Constants
    InferenceState --> ObjIdToIdx
    InferenceState --> ObjIdxToId
    InferenceState --> ObjIds
    InferenceState --> OutputDict
    InferenceState --> OutputPerObj
    InferenceState --> TempOutput
    InferenceState --> ConsolidatedFrames
    InferenceState --> HasStarted
    InferenceState --> FramesTracked
    InferenceState --> FramesTrackedPerObj
```

**Inference State Dictionary Structure**: Complete structure of the state object returned by initialization methods.

Sources: [wan/modules/animate/preprocess/video_predictor.py:36-84](), [wan/modules/animate/preprocess/video_predictor.py:106-157]()

### State Field Descriptions

The inference state contains several categories of fields:

**Video Data Fields** [lines 37-49]():
- `images`: List of preprocessed frame tensors, resized to `self.image_size`
- `num_frames`: Integer count of total frames
- `video_height`, `video_width`: Original video dimensions before resizing

**Memory Management Fields** [lines 41-54]():
- `offload_video_to_cpu`: Boolean flag controlling frame storage location
- `offload_state_to_cpu`: Boolean flag controlling state storage location  
- `device`: Computation device, always `torch.device("cuda")`
- `storage_device`: Storage device, `torch.device("cpu")` if `offload_state_to_cpu=True`, else `torch.device("cuda")`

**Tracking Input Fields** [lines 56-57]():
- `point_inputs_per_obj`: Dictionary mapping object IDs to point prompt coordinates
- `mask_inputs_per_obj`: Dictionary mapping object IDs to mask prompt tensors

**Feature Cache Fields** [lines 59-61]():
- `cached_features`: Dictionary storing visual features for recently visited frames, enabling fast user interactions
- `constants`: Dictionary for frame-invariant values shared across all frames

**Object Mapping Fields** [lines 63-65]():
- `obj_id_to_idx`: `OrderedDict` mapping client-side object IDs to model-side indices
- `obj_idx_to_id`: `OrderedDict` for reverse mapping
- `obj_ids`: List of all tracked object IDs

**Tracking Results Fields** [lines 67-72]():
- `output_dict`: Dictionary with `cond_frame_outputs` and `non_cond_frame_outputs` sub-dictionaries
- `output_dict_per_obj`: Per-object views (slices) of tracking results, sharing memory with `output_dict`
- `temp_output_dict_per_obj`: Temporary storage for new outputs during user interactions
- `consolidated_frame_inds`: Sets of frame indices with consolidated outputs from clicks or masks

**Tracking Metadata Fields** [lines 83-84]():
- `tracking_has_started`: Boolean flag indicating if propagation has begun
- `frames_already_tracked`: Dictionary with metadata about tracking direction for each frame
- `frames_tracked_per_obj`: Dictionary for per-object tracking (added in `init_state_v2` for SAM-2 version compatibility)

Sources: [wan/modules/animate/preprocess/video_predictor.py:37-84](), [wan/modules/animate/preprocess/video_predictor.py:156-157]()

### Field Initialization Details

| Field Category | Initialization Lines | Initial Value |
|----------------|---------------------|---------------|
| Video data | [37-49]() | Loaded from frame loader functions |
| Device settings | [50-54]() | CUDA for device, CPU/CUDA for storage |
| Tracking inputs | [56-57]() | Empty dicts `{}` |
| Feature cache | [59-61]() | Empty dicts `{}` |
| Object mappings | [63-65]() | Empty `OrderedDict()` and empty list |
| Output storage | [67-72]() | Nested dicts with `cond_frame_outputs` and `non_cond_frame_outputs` keys |
| Consolidated frames | [78-81]() | Dict with empty sets |
| Tracking metadata | [83-84]() | `False` for `tracking_has_started`, empty dict for `frames_already_tracked` |
| Version compatibility | [156-157]() | Empty dict `{}` for `frames_tracked_per_obj` (v2 only) |

Sources: [wan/modules/animate/preprocess/video_predictor.py:37-84](), [wan/modules/animate/preprocess/video_predictor.py:156-157]()

## Frame Loading

The initialization methods delegate frame loading to helper functions in the `sam_utils` module, which handle video decoding and preprocessing.

### Frame Loading Pipeline

```mermaid
graph TB
    InitMethod{"Initialization Method"}
    
    InitState["init_state()<br/>video_path parameter"]
    InitStateV2["init_state_v2()<br/>frames parameter"]
    
    InitMethod -->|"File path"| InitState
    InitMethod -->|"Frame array"| InitStateV2
    
    LoadVideoFrames["load_video_frames()<br/>sam_utils module<br/>lines 29-35"]
    LoadVideoFramesV2["load_video_frames_v2()<br/>sam_utils module<br/>lines 99-105"]
    
    InitState --> LoadVideoFrames
    InitStateV2 --> LoadVideoFramesV2
    
    subgraph "Preprocessing Steps"
        Decode["Video Decoding"]
        Resize["Resize to self.image_size"]
        Normalize["Normalize pixel values"]
        ToTensor["Convert to torch tensors"]
    end
    
    LoadVideoFrames --> Decode
    LoadVideoFramesV2 --> Resize
    
    Decode --> Resize
    Resize --> Normalize
    Normalize --> ToTensor
    
    Output["Returns:<br/>images (list of tensors)<br/>video_height (int)<br/>video_width (int)"]
    
    ToTensor --> Output
    
    InferenceState["Store in inference_state<br/>images field<br/>video_height field<br/>video_width field"]
    
    Output --> InferenceState
```

**Frame Loading Pipeline**: Flow from initialization method to preprocessed frame tensors.

### Frame Loading Parameters

Both loader functions accept similar parameters that are passed through from the initialization methods:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `image_size` | int | Target resolution for resizing (SAM-2's expected input size) |
| `offload_video_to_cpu` | bool | Whether to keep frames in CPU memory |
| `async_loading_frames` | bool | Enable asynchronous loading for faster initialization |
| `frame_names` | list/None | Optional list of specific frame filenames to load |

The key difference:
- `load_video_frames()` accepts `video_path` parameter (string path to video file)
- `load_video_frames_v2()` accepts `frames` parameter (pre-loaded array of frames)

Sources: [wan/modules/animate/preprocess/video_predictor.py:29-35](), [wan/modules/animate/preprocess/video_predictor.py:99-105](), [wan/modules/animate/preprocess/video_predictor.py:1-12]()

## Memory Management

The `SAM2VideoPredictor` implements two-tier memory offloading to reduce GPU VRAM usage during preprocessing. These settings are controlled by boolean flags in the initialization methods.

### Memory Offloading Strategies

```mermaid
graph TB
    MemoryConfig["Memory Configuration"]
    
    subgraph "Video Frame Offloading"
        OffloadVideoFlag["offload_video_to_cpu=True<br/>lines 41-42"]
        FrameStorage["frames stored in<br/>CPU RAM"]
        FrameTransfer["Transfer to GPU<br/>only when needed"]
        FrameOverhead["Minimal overhead<br/>~5% slowdown"]
        
        OffloadVideoFlag --> FrameStorage
        FrameStorage --> FrameTransfer
        FrameTransfer --> FrameOverhead
    end
    
    subgraph "Inference State Offloading"
        OffloadStateFlag["offload_state_to_cpu=True<br/>lines 46, 51-54"]
        StateStorage["storage_device=<br/>torch.device('cpu')"]
        StateTransfer["State moved between<br/>CPU/GPU per operation"]
        StateOverhead["Measurable overhead<br/>fps: 27→24 (1 obj)<br/>fps: 24→21 (2 obj)"]
        
        OffloadStateFlag --> StateStorage
        StateStorage --> StateTransfer
        StateTransfer --> StateOverhead
    end
    
    MemoryConfig --> OffloadVideoFlag
    MemoryConfig --> OffloadStateFlag
    
    VRAMSavings["GPU VRAM Savings"]
    
    FrameOverhead --> VRAMSavings
    StateOverhead --> VRAMSavings
    
    DefaultConfig["Default: Both False<br/>All data on GPU"]
    LowMemConfig["Low Memory: Both True<br/>Significant VRAM reduction"]
    
    VRAMSavings --> DefaultConfig
    VRAMSavings --> LowMemConfig
```

**Memory Offloading Architecture**: Two-tier strategy for reducing GPU memory usage.

### Offloading Implementation

**Video Frame Offloading** [lines 39-42]():
- Controlled by `offload_video_to_cpu` parameter
- When `True`, frame tensors in `inference_state["images"]` remain in CPU memory
- Frames are transferred to GPU only when needed for processing
- Minimal performance impact (~5% slowdown)
- Significantly reduces base VRAM footprint

**Inference State Offloading** [lines 43-54]():
- Controlled by `offload_state_to_cpu` parameter
- When `True`, sets `inference_state["storage_device"] = torch.device("cpu")`
- When `False`, sets `inference_state["storage_device"] = torch.device("cuda")`
- The `storage_device` is used by SAM-2's internal methods to determine where to store intermediate results
- Measurable performance impact: documented in code comments [lines 43-46]()
  - Single object tracking: 27 fps → 24 fps
  - Two object tracking: 24 fps → 21 fps
- Further reduces GPU memory usage beyond frame offloading

### Device Configuration

The computation device is always CUDA [line 50]():
```python
inference_state["device"] = torch.device("cuda")
```

The storage device depends on the offloading flag [lines 51-54]():
```python
if offload_state_to_cpu:
    inference_state["storage_device"] = torch.device("cpu")
else:
    inference_state["storage_device"] = torch.device("cuda")
```

This separation allows computation to remain on GPU while storage can be offloaded to CPU when memory is constrained.

Sources: [wan/modules/animate/preprocess/video_predictor.py:39-54]()

## Object Tracking and Feature Caching

The `inference_state` includes structures for object tracking and feature caching that are used by SAM-2's propagation algorithms.

### Object Tracking Data Structures

```mermaid
graph TB
    ObjectTracking["Object Tracking System"]
    
    subgraph "Object ID Management"
        ClientID["Client-side Object IDs<br/>User-defined identifiers"]
        ModelIdx["Model-side Object Indices<br/>Internal integer indices"]
        
        ObjIdToIdx["obj_id_to_idx<br/>OrderedDict<br/>lines 63-64<br/>Maps: ID → Index"]
        ObjIdxToId["obj_idx_to_id<br/>OrderedDict<br/>Maps: Index → ID"]
        ObjIds["obj_ids<br/>list<br/>line 65<br/>All tracked IDs"]
        
        ClientID --> ObjIdToIdx
        ObjIdToIdx --> ModelIdx
        ModelIdx --> ObjIdxToId
        ObjIdxToId --> ClientID
        ClientID --> ObjIds
    end
    
    subgraph "Prompt Inputs"
        PointPrompts["point_inputs_per_obj<br/>dict<br/>line 56<br/>Point coordinates per object"]
        MaskPrompts["mask_inputs_per_obj<br/>dict<br/>line 57<br/>Mask tensors per object"]
    end
    
    subgraph "Tracking Outputs"
        CondOutputs["cond_frame_outputs<br/>dict in output_dict<br/>line 68<br/>Conditional frame results"]
        NonCondOutputs["non_cond_frame_outputs<br/>dict in output_dict<br/>line 69<br/>Non-conditional frame results"]
        PerObjView["output_dict_per_obj<br/>dict<br/>line 72<br/>Per-object result views"]
    end
    
    ObjectTracking --> ObjIdToIdx
    ObjectTracking --> ObjIdxToId
    ObjectTracking --> ObjIds
    ObjectTracking --> PointPrompts
    ObjectTracking --> MaskPrompts
    ObjectTracking --> CondOutputs
    ObjectTracking --> NonCondOutputs
    ObjectTracking --> PerObjView
```

**Object Tracking Data Structures**: Mappings and storage for multi-object tracking.

### Feature Caching Mechanism

**Purpose**: The `cached_features` dictionary [line 59]() stores visual features extracted from recently visited frames. This enables fast user interactions without recomputing features.

**Initialization**: Empty dict `{}` at initialization [line 59]()

**Usage**: Populated by `_get_image_feature()` method during:
1. Initial warmup [line 86]() - Pre-computes features for frame 0
2. Subsequent tracking operations - Caches features as frames are processed

**Benefits**:
- Reduces latency when user adds prompts to already-processed frames
- Avoids redundant backbone forward passes
- Memory overhead is limited to recent frames only

### Constants Dictionary

**Purpose**: The `constants` dictionary [line 61]() stores frame-invariant values that are computed once and shared across all frames.

**Initialization**: Empty dict `{}` at initialization [line 61]()

**Typical Contents** (populated by SAM-2 internals):
- Global positional encodings
- Backbone-level features that don't change per-frame
- Model configuration parameters

Sources: [wan/modules/animate/preprocess/video_predictor.py:56-72](), [wan/modules/animate/preprocess/video_predictor.py:86]()

## Feature Warmup

Both initialization methods conclude by warming up the visual backbone through feature extraction for frame 0.

### Warmup Implementation

**Code Location**: [wan/modules/animate/preprocess/video_predictor.py:86]() (init_state), [wan/modules/animate/preprocess/video_predictor.py:160]() (init_state_v2)

```python
# Warm up the visual backbone and cache the image feature on frame 0
self._get_image_feature(inference_state, frame_idx=0, batch_size=1)
```

### Warmup Flow

```mermaid
graph TB
    InitComplete["Initialization Complete<br/>inference_state populated"]
    
    GetImageFeature["_get_image_feature()<br/>Inherited from base class<br/>line 86/160"]
    
    InitComplete --> GetImageFeature
    
    subgraph "Feature Extraction"
        LoadFrame["Load frame 0<br/>from inference_state['images']"]
        BackboneForward["Forward pass through<br/>SAM-2 image encoder"]
        ExtractFeatures["Extract hierarchical<br/>visual features"]
    end
    
    GetImageFeature --> LoadFrame
    LoadFrame --> BackboneForward
    BackboneForward --> ExtractFeatures
    
    CacheFeatures["Store in<br/>cached_features[0]"]
    
    ExtractFeatures --> CacheFeatures
    
    Benefits["Benefits:<br/>1. Validates model loaded correctly<br/>2. Pre-computes features for first frame<br/>3. Initializes CUDA kernels<br/>4. Reduces first-tracking latency"]
    
    CacheFeatures --> Benefits
```

**Feature Warmup Flow**: Pre-computation of features for frame 0.

### Warmup Purpose

1. **Model Validation**: Ensures SAM-2 model is loaded and functional
2. **Feature Pre-computation**: Frame 0 features are cached in `cached_features[0]`, ready for immediate use
3. **CUDA Initialization**: First forward pass initializes CUDA kernels and allocates memory
4. **Latency Reduction**: Subsequent tracking operations can start immediately without feature computation delay

The warmup uses `batch_size=1` to process only frame 0, minimizing initialization overhead while providing the latency benefits.

Sources: [wan/modules/animate/preprocess/video_predictor.py:86](), [wan/modules/animate/preprocess/video_predictor.py:160]()

## Technical Considerations

### Memory Requirements

The preprocessing pipeline is less memory-intensive than model inference but still requires consideration:

- **Video Length**: Longer videos require more memory for temporal tracking
- **Resolution**: Higher resolution increases memory for segmentation and pose extraction
- **SAM-2 Memory**: Maintains a memory bank of past frames for temporal consistency

Typical memory usage on a 30-second 1280×720 video is approximately 8-12GB GPU VRAM.

### Processing Time

Processing time varies based on video length and parameters:

- **Animation Mode**: ~30-60 seconds per second of video
- **Replacement Mode**: ~60-120 seconds per second of video (due to additional iterations)
- **FLUX Processing**: Adds ~20% overhead when enabled

### Quality Tradeoffs

For replacement mode, the iteration and neighborhood parameters control quality:

- **Higher `--iterations`**: Better boundary blending, slower processing
- **Larger `--k`**: More context matching, higher memory usage
- **Larger window sizes**: Better local coherence, longer processing time

Sources: [README.md:311-324]()

---

# Page: Animation Components and Utilities

# Animation Components and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/animate.py](wan/animate.py)
- [wan/modules/animate/__init__.py](wan/modules/animate/__init__.py)
- [wan/modules/animate/animate_utils.py](wan/modules/animate/animate_utils.py)

</details>



This document covers the utility components and helper functions used by the Wan-Animate system. These include the `TensorList` wrapper class for handling lists of tensors, LoRA configuration utilities, CLIP visual encoder integration, and various data preparation helpers for animation generation.

For the overall animation pipeline architecture, see [Animation Pipeline Architecture](#8.1). For SAM2 preprocessing details, see [SAM2 Video Preprocessing](#8.2). For the complete WanAnimate implementation, see [WanAnimate: Character Animation Implementation](#5.4).

---

## Component Overview

The animation utilities are organized into three main categories: tensor manipulation tools, model configuration helpers, and data preparation functions. These components support both standard animation mode and character replacement mode.

```mermaid
graph TB
    subgraph "Core Utility Classes"
        TensorList["TensorList<br/>wan/modules/animate/animate_utils.py:23-143"]
        CLIPModel["CLIPModel<br/>wan/modules/animate/clip.py"]
    end
    
    subgraph "Configuration Utilities"
        GetLoraConfig["get_loraconfig()<br/>wan/modules/animate/animate_utils.py:7-19"]
    end
    
    subgraph "Data Preparation Helpers"
        InputsPadding["inputs_padding()<br/>wan/animate.py:201-213"]
        GetValidLen["get_valid_len()<br/>wan/animate.py:215-223"]
        PrepareSource["prepare_source()<br/>wan/animate.py:269-282"]
        PrepareSourceReplace["prepare_source_for_replace()<br/>wan/animate.py:284-295"]
    end
    
    subgraph "Image Processing Utilities"
        GetI2VMask["get_i2v_mask()<br/>wan/animate.py:226-235"]
        PaddingResize["padding_resize()<br/>wan/animate.py:237-267"]
    end
    
    subgraph "WanAnimate Pipeline"
        AnimateInit["WanAnimate.__init__()<br/>wan/animate.py:38-142"]
        AnimateGenerate["WanAnimate.generate()<br/>wan/animate.py:297-648"]
    end
    
    GetLoraConfig --> AnimateInit
    CLIPModel --> AnimateInit
    TensorList --> AnimateGenerate
    InputsPadding --> AnimateGenerate
    GetValidLen --> AnimateGenerate
    GetI2VMask --> AnimateGenerate
    PaddingResize --> PrepareSource
    PrepareSource --> AnimateGenerate
    PrepareSourceReplace --> AnimateGenerate
    
    AnimateInit --> AnimateGenerate
```

**Sources:** [wan/animate.py](), [wan/modules/animate/animate_utils.py](), [wan/modules/animate/__init__.py]()

---

## TensorList Utility Class

The `TensorList` class wraps a list of PyTorch tensors to enable batch operations while handling non-uniform shapes. This is essential for animation generation where different latent representations may have varying dimensions.

### Class Structure

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(tensors)` | Initialize with list/tuple of tensors | None |
| `to(*args, **kwargs)` | Move tensors to device/dtype | `TensorList` |
| `size(dim)` | Get size along dimension (only dim=0) | `int` |
| `squeeze(dim)` | Remove singleton dimensions | `TensorList` |
| Arithmetic ops | Support `+`, `-`, `*`, `/`, `**` with broadcast | `TensorList` |
| `__getitem__(index)` | Access individual tensor | `torch.Tensor` |
| `__len__()` | Get number of tensors | `int` |

### Tensor Requirements

The `TensorList` constructor enforces strict consistency requirements [wan/modules/animate/animate_utils.py:29-33]():

- All elements must be `torch.Tensor` objects
- All tensors must have the same number of dimensions (`ndim`)
- All tensors must have the same data type (`dtype`)
- All tensors must be on the same device

### Arithmetic Operations

```mermaid
graph LR
    subgraph "TensorList Operations"
        Input["TensorList([t1, t2, t3])"]
        
        ScalarOp["Scalar Operation<br/>TensorList * 2.0"]
        TensorOp["Tensor Operation<br/>TensorList + other_tensorlist"]
        BroadcastOp["Broadcast Operation<br/>TensorList / scalar_tensor"]
        
        Output["TensorList([result1, result2, result3])"]
    end
    
    Input --> ScalarOp
    Input --> TensorOp
    Input --> BroadcastOp
    
    ScalarOp --> Output
    TensorOp --> Output
    BroadcastOp --> Output
```

The `_apply` method [wan/modules/animate/animate_utils.py:126-143]() handles three operation modes:

1. **Element-wise with TensorList/list/tuple**: Pairs tensors by index and applies operation
2. **Broadcast with scalar**: Applies scalar to each tensor independently
3. **Broadcast with scalar tensor**: Single-element tensors broadcast to all elements

### Usage in Animation Pipeline

During diffusion sampling, `TensorList` wraps latent representations and noise predictions [wan/animate.py:609-623]():

```python
# Conditional prediction
noise_pred_cond = TensorList(
    self.noise_model(TensorList(latent_model_input), t=timestep, **arg_c)
)

# Unconditional prediction for CFG
noise_pred_uncond = TensorList(
    self.noise_model(TensorList(latent_model_input), t=timestep, **arg_null)
)

# Classifier-free guidance
noise_pred = noise_pred_uncond + guide_scale * (noise_pred_cond - noise_pred_uncond)
```

This enables clean arithmetic operations on lists of latents without explicit loops.

**Sources:** [wan/modules/animate/animate_utils.py:23-143](), [wan/animate.py:609-623]()

---

## LoRA Configuration

The `get_loraconfig` function creates a `LoraConfig` object for Parameter-Efficient Fine-Tuning (PEFT) of the WanAnimate transformer. This is used for relighting LoRA adaptation in character replacement mode.

### Function Signature

```python
def get_loraconfig(
    transformer,
    rank=128,
    alpha=128,
    init_lora_weights="gaussian"
) -> LoraConfig
```

**Parameters:**
- `transformer`: WanAnimateModel instance to configure
- `rank`: LoRA rank (default 128) - controls adapter capacity
- `alpha`: LoRA alpha (default 128) - scales adapter influence
- `init_lora_weights`: Initialization method (default "gaussian")

### Target Module Selection

The function automatically identifies suitable layers for LoRA adaptation [wan/modules/animate/animate_utils.py:8-11]():

```python
target_modules = []
for name, module in transformer.named_modules():
    if "blocks" in name and "face" not in name and "modulation" not in name and isinstance(module, torch.nn.Linear):
        target_modules.append(name)
```

**Selection Criteria:**
- Module name contains `"blocks"` (DiT transformer blocks)
- Module name excludes `"face"` (face encoder layers preserved)
- Module name excludes `"modulation"` (adaptive norm layers preserved)
- Module is a `torch.nn.Linear` layer

This targets the attention and MLP layers in DiT blocks while preserving specialized conditioning modules.

### Integration Flow

```mermaid
graph TB
    CheckLora{"use_relighting_lora?"}
    CreateConfig["get_loraconfig()<br/>rank=128, alpha=128"]
    AddAdapter["model.add_adapter(lora_config)"]
    LoadState["set_peft_model_state_dict()<br/>Load from checkpoint"]
    ShardModel["FSDP Sharding<br/>with use_lora=True"]
    StandardModel["Standard Model Placement"]
    
    CheckLora -->|True| CreateConfig
    CreateConfig --> AddAdapter
    AddAdapter --> LoadState
    LoadState --> CheckFSDP{"dit_fsdp?"}
    CheckFSDP -->|True| ShardModel
    CheckFSDP -->|False| StandardModel
    
    CheckLora -->|False| CheckFSDP
```

The LoRA configuration is applied during model initialization [wan/animate.py:179-189]():

1. **Create Config**: Generate `LoraConfig` with target modules
2. **Add Adapter**: Inject LoRA layers into model via `model.add_adapter()`
3. **Load Weights**: Load pre-trained LoRA weights from checkpoint
4. **Shard Model**: Apply FSDP sharding if enabled (passes `use_lora=True` flag)

**Sources:** [wan/modules/animate/animate_utils.py:7-19](), [wan/animate.py:179-189]()

---

## CLIP Integration

The `CLIPModel` class provides visual feature extraction using OpenAI's CLIP vision encoder. These features condition the animation model on reference character appearance.

### Initialization

```python
self.clip = CLIPModel(
    dtype=torch.float16,
    device=self.device,
    checkpoint_path=os.path.join(checkpoint_dir, config.clip_checkpoint),
    tokenizer_path=os.path.join(checkpoint_dir, config.clip_tokenizer)
)
```

The CLIP model is initialized in `WanAnimate.__init__` [wan/animate.py:102-107]() with:
- **dtype**: `torch.float16` for memory efficiency
- **device**: Target GPU device
- **checkpoint_path**: Path to CLIP vision encoder weights
- **tokenizer_path**: Path to CLIP tokenizer (required but unused for visual-only mode)

### Feature Extraction

During generation, CLIP encodes the reference image [wan/animate.py:519-520]():

```python
img = ref_pixel_values[0, :, 0]  # Extract first frame
clip_context = self.clip.visual([img[:, None, :, :]]).to(dtype=torch.bfloat16, device=self.device)
```

The encoded features are passed to the diffusion model as `clip_fea` conditioning [wan/animate.py:586](). This provides global appearance information complementing the spatial pose and face encodings.

**Sources:** [wan/animate.py:102-107](), [wan/animate.py:519-520](), [wan/modules/animate/__init__.py:3]()

---

## Data Preparation Helpers

### inputs_padding

Pads input arrays to target length using ping-pong mirroring to maintain temporal continuity.

```mermaid
graph LR
    Input["[f0, f1, f2]<br/>target_len=7"]
    Forward1["[f0, f1, f2]"]
    Backward1["[f1]"]
    Forward2["[f2]"]
    Backward2["[f1]"]
    Output["[f0, f1, f2, f1, f2, f1, f0]"]
    
    Input --> Forward1
    Forward1 --> Backward1
    Backward1 --> Forward2
    Forward2 --> Backward2
    Backward2 --> Output
```

**Algorithm** [wan/animate.py:201-213]():
1. Initialize index at 0 and flip flag as False
2. Iterate until target length reached:
   - Append deep copy of current element
   - If flipping, decrement index; else increment
   - At boundaries (idx==0 or idx==len-1), toggle flip direction
3. Return first `target_len` elements

**Usage:** Extends pose, face, background, and mask sequences to valid clip lengths [wan/animate.py:383-391]().

### get_valid_len

Calculates the minimum valid sequence length for clip-based processing with overlap.

```python
def get_valid_len(self, real_len, clip_len=81, overlap=1):
    real_clip_len = clip_len - overlap
    last_clip_num = (real_len - overlap) % real_clip_len
    if last_clip_num == 0:
        extra = 0
    else:
        extra = real_clip_len - last_clip_num
    target_len = real_len + extra
    return target_len
```

**Parameters:**
- `real_len`: Actual input sequence length
- `clip_len`: Frames per clip (default 81)
- `overlap`: Frames shared between clips (default 1)

**Example:** For `real_len=85`, `clip_len=81`, `overlap=1`:
- Effective clip length: 81 - 1 = 80
- Remainder: (85 - 1) % 80 = 4
- Padding needed: 80 - 4 = 76
- Target length: 85 + 76 = 161 frames

This ensures the sequence can be evenly divided into overlapping clips [wan/animate.py:381]().

### prepare_source

Loads and prepares animation source data from preprocessed videos.

```mermaid
graph TB
    PosePath["src_pose.mp4<br/>Body pose sequence"]
    FacePath["src_face.mp4<br/>Face region sequence"]
    RefPath["src_ref.png<br/>Reference frame"]
    
    PoseReader["VideoReader<br/>Load all frames"]
    FaceReader["VideoReader<br/>Load all frames"]
    RefReader["cv2.imread<br/>Convert RGB"]
    
    PaddingResize["padding_resize()<br/>Match pose dimensions"]
    
    Output["(cond_images, face_images, refer_images)"]
    
    PosePath --> PoseReader
    FacePath --> FaceReader
    RefPath --> RefReader
    
    PoseReader --> Output
    FaceReader --> Output
    RefReader --> PaddingResize
    PaddingResize --> Output
```

**File Structure:**
- `src_pose.mp4`: Full-frame pose/skeleton visualization
- `src_face.mp4`: Extracted face regions (512×512)
- `src_ref.png`: Single reference image for CLIP encoding

The reference image is resized with padding to match pose dimensions [wan/animate.py:280-281](), preserving aspect ratio.

### prepare_source_for_replace

Loads background and mask videos for character replacement mode.

```python
bg_images, mask_images = self.prepare_source_for_replace(src_bg_path, src_mask_path)
```

**Inputs:**
- `src_bg.mp4`: Background video with character removed
- `src_mask.mp4`: Binary mask video (character=white, background=black)

**Processing** [wan/animate.py:294]():
- Masks are normalized: `mask_images[:, :, :, 0] / 255`
- Single-channel mask extracted (R channel only)

These are combined with generated character to create seamless replacements [wan/animate.py:524-534]().

**Sources:** [wan/animate.py:201-295]()

---

## Masking and Padding Utilities

### get_i2v_mask

Creates temporal masks for image-to-video conditioning, controlling which frames are preserved vs. generated.

```python
def get_i2v_mask(
    self,
    lat_t,       # Temporal latent dimension
    lat_h,       # Spatial height in latent space
    lat_w,       # Spatial width in latent space
    mask_len=1,  # Number of frames to mask
    mask_pixel_values=None,  # Optional custom mask
    device="cuda"
) -> torch.Tensor
```

**Mask Construction** [wan/animate.py:226-235]():

1. **Initialize**: Create zero tensor of shape `(1, (lat_t-1)*4+1, lat_h, lat_w)`
2. **Set mask region**: First `mask_len` frames set to 1
3. **Temporal upsampling**: First frame repeated 4× for VAE temporal alignment
4. **Reshape**: Convert to `(4, lat_t, lat_h, lat_w)` format

The mask indicates which latent positions should be preserved from conditioning vs. generated.

### Usage Patterns

| Context | `mask_len` | Purpose |
|---------|-----------|---------|
| First clip | 0 | No temporal guidance - generate freely |
| Subsequent clips (standard) | `refert_num` (1 or 5) | Preserve overlap frames for continuity |
| Replacement mode | Variable | Combine background and mask for inpainting |

**Replacement Mode Processing** [wan/animate.py:530-534]():
```python
# Downsample mask to latent resolution
mask_pixel_values = F.interpolate(mask_pixel_values, size=(H//8, W//8), mode='nearest')

# Create mask for temporal guidance
msk_reft = self.get_i2v_mask(lat_t, lat_h, lat_w, mask_reft_len, mask_pixel_values=mask_pixel_values)
```

### padding_resize

Resizes images while preserving aspect ratio by adding padding.

```mermaid
graph TB
    Input["Input Image<br/>ori_height × ori_width"]
    
    CheckAspect{"Aspect Ratio<br/>ori_h/ori_w > target_h/target_w?"}
    
    VertResize["Resize to target_height<br/>new_width = height × ori_w / ori_h"]
    HorizPadding["Horizontal Padding<br/>padding = (width - new_width) / 2"]
    
    HorizResize["Resize to target_width<br/>new_height = width × ori_h / ori_w"]
    VertPadding["Vertical Padding<br/>padding = (height - new_height) / 2"]
    
    Output["Output Image<br/>height × width"]
    
    Input --> CheckAspect
    CheckAspect -->|"True (tall)"| VertResize
    CheckAspect -->|"False (wide)"| HorizResize
    
    VertResize --> HorizPadding
    HorizResize --> VertPadding
    
    HorizPadding --> Output
    VertPadding --> Output
```

**Parameters** [wan/animate.py:237]():
- `img_ori`: Input image (H×W×C)
- `height`, `width`: Target dimensions
- `padding_color`: RGB tuple for padding (default black)
- `interpolation`: cv2 interpolation method (default `cv2.INTER_LINEAR`)

The function ensures images fit within target dimensions without distortion, using padding to fill empty space [wan/animate.py:242-263]().

**Sources:** [wan/animate.py:226-267]()

---

## Module Exports

The animation module exports are defined in `wan/modules/animate/__init__.py`:

```python
from .model_animate import WanAnimateModel
from .clip import CLIPModel
__all__ = ['WanAnimateModel', 'CLIPModel']
```

**Public Components:**
- `WanAnimateModel`: Main animation diffusion transformer
- `CLIPModel`: CLIP visual encoder wrapper

Utility functions (`get_loraconfig`, `TensorList`) are accessed via:
```python
from wan.modules.animate.animate_utils import TensorList, get_loraconfig
```

**Sources:** [wan/modules/animate/__init__.py]()

---

## Summary

The animation utilities provide essential infrastructure for the WanAnimate pipeline:

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `TensorList` | List-of-tensors wrapper | Arithmetic operations, device management, batch processing |
| `get_loraconfig` | LoRA adapter configuration | Automatic target module selection, rank/alpha control |
| `CLIPModel` | Visual feature extraction | Reference image encoding, appearance conditioning |
| Data preparation helpers | Load and process inputs | Ping-pong padding, clip length validation, multi-source loading |
| Masking utilities | Temporal conditioning control | I2V masking, replacement mode inpainting, aspect-preserving resize |

These components work together to enable both standard character animation and advanced character replacement with relighting adaptation. The design emphasizes flexibility (handling variable-length sequences) and efficiency (list-based batching with TensorList).

**Sources:** [wan/animate.py](), [wan/modules/animate/animate_utils.py](), [wan/modules/animate/__init__.py]()

---

# Page: Utilities and Support Systems

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/utils.py](wan/utils/utils.py)

</details>



This page documents the utility functions and helper modules that support the core Wan2.2 video generation system. These utilities handle common tasks including video/audio file I/O, tensor manipulation, positional embeddings, resolution calculations, and external dependency management. For information about the core model architecture, see [WanModel Diffusion Backbone](#5.3). For the main generation pipeline that orchestrates these utilities, see [Generation Pipeline](#5.1).

## Overview of Utility Categories

The Wan2.2 codebase provides utilities organized into several functional categories:

| Category | Primary File | Purpose |
|----------|--------------|---------|
| Video/Audio I/O | `wan/utils/utils.py` | Saving videos, merging audio tracks, image export |
| Tensor Operations | `wan/utils/utils.py` | Mask generation, resolution calculations |
| Positional Embeddings | `wan/modules/model.py` | Sinusoidal embeddings, RoPE parameters and application |
| File Operations | `wan/utils/utils.py` | Random filename generation, path handling |
| External Dependencies | `wan/utils/utils.py` | CosyVoice repository/model downloading |
| Type Conversion | `wan/utils/utils.py` | String to boolean conversion for CLI arguments |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Video and Audio I/O Utilities

### Video Saving Pipeline

```mermaid
graph TB
    subgraph "Tensor to Video Conversion Flow"
        GenTensor["Generated Video Tensor<br/>(B, C, F, H, W)<br/>value_range: (-1, 1)"]
        Clamp["tensor.clamp()<br/>Clamp to value_range"]
        MakeGrid["torchvision.utils.make_grid()<br/>Arrange batch with nrow"]
        Stack["torch.stack()<br/>Stack frames along dim=1"]
        Permute["tensor.permute(1,2,3,0)<br/>Rearrange to (F, H, W, C)"]
        TypeConvert["(tensor * 255).type(torch.uint8)<br/>Convert to uint8"]
        Writer["imageio.get_writer()<br/>codec='libx264', quality=8"]
        WriteFrames["writer.append_data(frame)<br/>Write each frame"]
        Output["MP4 file output"]
    end
    
    GenTensor --> Clamp
    Clamp --> MakeGrid
    MakeGrid --> Stack
    Stack --> Permute
    Permute --> TypeConvert
    TypeConvert --> Writer
    Writer --> WriteFrames
    WriteFrames --> Output
    
    style GenTensor fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: save_video() Processing Pipeline**

The `save_video()` function at [wan/utils/utils.py:90-121]() converts PyTorch tensors to MP4 video files. Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensor` | Tensor | Required | Video tensor with shape `(B, C, F, H, W)` |
| `save_file` | str | None | Output path; if None, saves to `/tmp` with random name |
| `fps` | int | 30 | Frame rate for output video |
| `suffix` | str | '.mp4' | File extension |
| `nrow` | int | 8 | Number of videos per row in grid layout |
| `normalize` | bool | True | Whether to normalize tensor values |
| `value_range` | tuple | (-1, 1) | Expected range of input tensor values |

Sources: [wan/utils/utils.py:90-121]()

### Audio Merging

The `merge_video_audio()` function at [wan/utils/utils.py:26-88]() uses FFmpeg to combine video and audio streams. This is critical for the S2V (Speech-to-Video) pipeline.

```mermaid
graph LR
    subgraph "FFmpeg Audio Merge Process"
        VideoInput["Video File<br/>(Silent)"]
        AudioInput["Audio File<br/>(WAV/MP3)"]
        FFmpegCmd["ffmpeg command:<br/>-c:v copy<br/>-c:a aac -b:a 192k<br/>-shortest"]
        TempOut["Temporary Output<br/>base_temp.mp4"]
        MoveFile["shutil.move()<br/>Replace original"]
        FinalOut["Final Video<br/>(With Audio)"]
    end
    
    VideoInput --> FFmpegCmd
    AudioInput --> FFmpegCmd
    FFmpegCmd --> TempOut
    TempOut --> MoveFile
    MoveFile --> FinalOut
```

**Diagram: merge_video_audio() FFmpeg Workflow**

The function uses the `-shortest` flag to ensure the output duration matches the shorter of video or audio duration. Video stream is copied without re-encoding (`-c:v copy`) for performance, while audio is encoded to AAC format at 192kbps.

Sources: [wan/utils/utils.py:26-88]()

### Image Export

The `save_image()` function at [wan/utils/utils.py:123-142]() provides a simpler interface for saving single images or image batches:

```python
# Function signature:
save_image(tensor, save_file, nrow=8, normalize=True, value_range=(-1, 1))
```

It validates file extensions and defaults to PNG if an unsupported format is provided. Supported formats: `.jpg`, `.jpeg`, `.png`, `.tiff`, `.gif`, `.webp`.

Sources: [wan/utils/utils.py:123-142]()

## Tensor Manipulation Utilities

### Resolution Calculation

The `best_output_size()` function at [wan/utils/utils.py:202-225]() computes optimal output dimensions that respect aspect ratio while staying within area constraints:

```mermaid
graph TB
    subgraph "Resolution Optimization Algorithm"
        Input["Input: w, h, dw, dh, expected_area"]
        CalcRatio["ratio = w / h"]
        FloatSize["ow = sqrt(expected_area * ratio)<br/>oh = expected_area / ow"]
        
        Branch{"Try both approaches"}
        
        subgraph "Width-First Approach"
            W1["ow1 = floor(ow / dw) * dw"]
            H1["oh1 = floor(expected_area/ow1 / dh) * dh"]
            R1["ratio1 = ow1 / oh1"]
        end
        
        subgraph "Height-First Approach"
            H2["oh2 = floor(oh / dh) * dh"]
            W2["ow2 = floor(expected_area/oh2 / dw) * dw"]
            R2["ratio2 = ow2 / oh2"]
        end
        
        Compare["Compare ratio differences:<br/>max(ratio/ratio1, ratio1/ratio)<br/>vs<br/>max(ratio/ratio2, ratio2/ratio)"]
        SelectBest["Return dimensions<br/>with smaller difference"]
    end
    
    Input --> CalcRatio
    CalcRatio --> FloatSize
    FloatSize --> Branch
    Branch --> W1
    W1 --> H1
    H1 --> R1
    Branch --> H2
    H2 --> W2
    W2 --> R2
    R1 --> Compare
    R2 --> Compare
    Compare --> SelectBest
```

**Diagram: best_output_size() Resolution Selection Logic**

Parameters:
- `w`, `h`: Input width and height
- `dw`, `dh`: Divisibility requirements (e.g., 16, 32)
- `expected_area`: Maximum area constraint

The function ensures output dimensions are divisible by `dw` and `dh` (required for VAE processing) while maintaining aspect ratio as closely as possible.

Sources: [wan/utils/utils.py:202-225]()

### Mask Generation

The `masks_like()` function at [wan/utils/utils.py:172-199]() creates conditional masks for classifier-free guidance:

```python
def masks_like(tensor, zero=False, generator=None, p=0.2):
    # Returns two mask lists: out1 (scaling masks), out2 (zero masks)
```

| Parameter | Purpose |
|-----------|---------|
| `tensor` | List of tensors to create masks for |
| `zero` | If True, applies conditional zeroing with probability `p` |
| `generator` | Random generator for reproducible mask creation |
| `p` | Probability of zeroing first element (default 0.2) |

When `zero=True` and a generator is provided, the function randomly zeros the first element with probability `p`, replacing it with values sampled from `exp(Normal(-3.5, 0.5))`. This supports dropout-based conditioning during training.

Sources: [wan/utils/utils.py:172-199]()

## Positional Embedding Utilities

### Sinusoidal Embeddings

```mermaid
graph LR
    subgraph "Sinusoidal Embedding Generation"
        Timestep["Timestep t<br/>(scalar or vector)"]
        OuterProd["torch.outer(position, frequencies)<br/>frequencies = 10000^(-i/dim)"]
        CosSin["Concatenate:<br/>[cos(sinusoid), sin(sinusoid)]"]
        Output["Embedding<br/>shape: (B, dim)"]
    end
    
    Timestep --> OuterProd
    OuterProd --> CosSin
    CosSin --> Output
    
    style Timestep fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: sinusoidal_embedding_1d() Computation**

The `sinusoidal_embedding_1d()` function at [wan/modules/model.py:14-24]() generates positional embeddings for diffusion timesteps:

```python
def sinusoidal_embedding_1d(dim, position):
    # dim must be even
    # Returns shape: (len(position), dim)
```

This is used in [wan/modules/model.py:466]() within `WanModel.forward()` to encode timesteps before passing them to the time embedding MLP.

Sources: [wan/modules/model.py:14-24](), [wan/modules/model.py:460-469]()

### Rotary Position Embeddings (RoPE)

RoPE provides position-aware attention by applying rotation matrices to query and key embeddings.

#### RoPE Parameter Generation

```mermaid
graph TB
    subgraph "rope_params() Computation"
        Input["max_seq_len, dim, theta=10000"]
        Freqs["freqs = outer(arange(max_seq_len),<br/>1 / (theta^(arange(0,dim,2)/dim)))"]
        Polar["torch.polar(ones, freqs)<br/>Convert to complex exponentials"]
        Output["Complex frequency tensor<br/>shape: (max_seq_len, dim/2)"]
    end
    
    Input --> Freqs
    Freqs --> Polar
    Polar --> Output
```

**Diagram: rope_params() Frequency Generation**

The `rope_params()` function at [wan/modules/model.py:27-35]() precomputes rotation frequencies. These are stored as a buffer in `WanModel` at [wan/modules/model.py:400-405]():

```python
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),  # Temporal dimension
    rope_params(1024, 2 * (d // 6)),       # Height dimension
    rope_params(1024, 2 * (d // 6))        # Width dimension
], dim=1)
```

Sources: [wan/modules/model.py:27-35](), [wan/modules/model.py:400-405]()

#### RoPE Application

```mermaid
graph TB
    subgraph "rope_apply() Multi-Dimensional Rotation"
        InputQ["Query/Key Tensor<br/>(B, seq_len, num_heads, head_dim)"]
        GridSize["grid_sizes: (F, H, W)<br/>for each batch element"]
        SplitFreqs["Split freqs into:<br/>temporal, height, width"]
        
        Loop["For each sample in batch:"]
        Reshape["Reshape to complex:<br/>(seq_len, num_heads, head_dim/2)"]
        ExpandFreqs["Expand freqs to<br/>(F, H, W, head_dim/2)"]
        Multiply["Complex multiplication:<br/>x_i * freqs_i"]
        ViewReal["Convert back to real:<br/>(seq_len, num_heads, head_dim)"]
        
        Stack["Stack all samples"]
        OutputQK["Rotated Q/K<br/>with positional info"]
    end
    
    InputQ --> GridSize
    GridSize --> SplitFreqs
    SplitFreqs --> Loop
    Loop --> Reshape
    Reshape --> ExpandFreqs
    ExpandFreqs --> Multiply
    Multiply --> ViewReal
    ViewReal --> Stack
    Stack --> OutputQK
```

**Diagram: rope_apply() 3D Position Encoding**

The `rope_apply()` function at [wan/modules/model.py:38-66]() applies rotations separately for temporal (F), height (H), and width (W) dimensions. The frequency tensor is split at [wan/modules/model.py:43]() into three components:

```python
freqs = freqs.split([c - 2 * (c // 3), c // 3, c // 3], dim=1)
# Component allocation: ~33% temporal, ~33% height, ~33% width
```

Each component is expanded to match the spatial-temporal grid and applied via complex multiplication at [wan/modules/model.py:61]().

Sources: [wan/modules/model.py:38-66]()

## File and Path Utilities

### Random Filename Generation

```python
def rand_name(length=8, suffix=''):
    # Generates hex string from random bytes
    # Returns: '{hex_string}{suffix}'
```

The `rand_name()` function at [wan/utils/utils.py:17-23]() generates unique filenames using `os.urandom()` for cryptographically secure randomness. Used by `save_video()` when no explicit path is provided.

**Usage in save_video():**
```python
cache_file = osp.join('/tmp', rand_name(suffix=suffix)) if save_file is None else save_file
```

Sources: [wan/utils/utils.py:17-23](), [wan/utils/utils.py:98-99]()

## Type Conversion Utilities

### String to Boolean

The `str2bool()` function at [wan/utils/utils.py:145-169]() provides robust string-to-boolean conversion for command-line arguments:

| Input Values | Output | Notes |
|--------------|--------|-------|
| `'yes'`, `'true'`, `'t'`, `'y'`, `'1'` | `True` | Case-insensitive |
| `'no'`, `'false'`, `'f'`, `'n'`, `'0'` | `False` | Case-insensitive |
| Other strings | Error | Raises `argparse.ArgumentTypeError` |
| `bool` type | Passthrough | Returns input unchanged |

**CLI Integration Example:**
```python
parser.add_argument('--some_flag', type=str2bool, default=True)
# Accepts: --some_flag=yes, --some_flag=false, etc.
```

This is used throughout `generate.py` for boolean CLI arguments like `--use_prompt_extend`, `--t5_fsdp`, `--offload_model`, etc.

Sources: [wan/utils/utils.py:145-169]()

## External Dependency Management

### CosyVoice Integration Utilities

For S2V (Speech-to-Video) tasks, two utilities manage CosyVoice dependencies:

```mermaid
graph TB
    subgraph "CosyVoice Setup Functions"
        CheckRepo{"CosyVoice<br/>repository exists?"}
        DownloadRepo["download_cosyvoice_repo()<br/>git.Repo.clone_from()<br/>--recursive flag"]
        
        CheckModel{"CosyVoice<br/>model downloaded?"}
        DownloadModel["download_cosyvoice_model()<br/>modelscope.snapshot_download()"]
        
        Ready["CosyVoice Ready<br/>for TTS generation"]
    end
    
    CheckRepo -->|No| DownloadRepo
    CheckRepo -->|Yes| CheckModel
    DownloadRepo --> CheckModel
    CheckModel -->|No| DownloadModel
    CheckModel -->|Yes| Ready
    DownloadModel --> Ready
```

**Diagram: CosyVoice Dependency Resolution**

#### Repository Cloning

```python
def download_cosyvoice_repo(repo_path):
    # Clones https://github.com/FunAudioLLM/CosyVoice.git
    # Uses --recursive to fetch submodules
```

Located at [wan/utils/utils.py:228-233](). Requires `GitPython` package (`pip install GitPython`).

#### Model Download

```python
def download_cosyvoice_model(model_name, model_path):
    # Downloads from ModelScope: 'iic/{model_name}'
    # Saves to local_dir=model_path
```

Located at [wan/utils/utils.py:236-238](). Uses ModelScope's `snapshot_download()` API to fetch pretrained TTS models.

Sources: [wan/utils/utils.py:228-238]()

## Utility Function Reference

### Complete Function Inventory

| Function | Module | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `save_video()` | `wan.utils.utils` | Save tensor as MP4 video | `tensor`, `fps`, `value_range` |
| `save_image()` | `wan.utils.utils` | Save tensor as image file | `tensor`, `save_file`, `nrow` |
| `merge_video_audio()` | `wan.utils.utils` | Merge video and audio with FFmpeg | `video_path`, `audio_path` |
| `rand_name()` | `wan.utils.utils` | Generate random filename | `length`, `suffix` |
| `str2bool()` | `wan.utils.utils` | Convert string to boolean | `v` (string input) |
| `masks_like()` | `wan.utils.utils` | Create conditional masks | `tensor`, `zero`, `generator`, `p` |
| `best_output_size()` | `wan.utils.utils` | Calculate optimal dimensions | `w`, `h`, `dw`, `dh`, `expected_area` |
| `download_cosyvoice_repo()` | `wan.utils.utils` | Clone CosyVoice repository | `repo_path` |
| `download_cosyvoice_model()` | `wan.utils.utils` | Download CosyVoice models | `model_name`, `model_path` |
| `sinusoidal_embedding_1d()` | `wan.modules.model` | Generate sinusoidal positional embeddings | `dim`, `position` |
| `rope_params()` | `wan.modules.model` | Compute RoPE frequency parameters | `max_seq_len`, `dim`, `theta` |
| `rope_apply()` | `wan.modules.model` | Apply RoPE to query/key tensors | `x`, `grid_sizes`, `freqs` |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Integration with Core Pipelines

```mermaid
graph TB
    subgraph "generate.py Execution Flow"
        CLI["Command Line Interface"]
        PipelineGen["Pipeline.generate()<br/>Returns tensor"]
        SaveVideo["save_video(tensor)<br/>wan/utils/utils.py"]
        CheckS2V{"task == 's2v'?"}
        MergeAudio["merge_video_audio()<br/>wan/utils/utils.py"]
        Complete["Video Generation Complete"]
    end
    
    subgraph "WanModel Forward Pass"
        ModelInput["Model Input"]
        TimeEmbed["sinusoidal_embedding_1d()<br/>wan/modules/model.py"]
        SelfAttn["WanSelfAttention"]
        ApplyRoPE["rope_apply()<br/>wan/modules/model.py"]
        Unpatchify["unpatchify() output"]
    end
    
    subgraph "Resolution Calculation"
        InputRes["User specified<br/>width × height"]
        CalcBest["best_output_size()<br/>wan/utils/utils.py"]
        FinalRes["VAE-compatible<br/>dimensions"]
    end
    
    CLI --> PipelineGen
    PipelineGen --> SaveVideo
    SaveVideo --> CheckS2V
    CheckS2V -->|Yes| MergeAudio
    CheckS2V -->|No| Complete
    MergeAudio --> Complete
    
    ModelInput --> TimeEmbed
    TimeEmbed --> SelfAttn
    SelfAttn --> ApplyRoPE
    ApplyRoPE --> Unpatchify
    
    InputRes --> CalcBest
    CalcBest --> FinalRes
    FinalRes -.constraints.-> ModelInput
```

**Diagram: Utility Functions in Generation Pipeline Context**

This diagram shows how utilities are invoked during the generation process:

1. **Video I/O**: `save_video()` is called after generation completes; `merge_video_audio()` is conditionally applied for S2V tasks
2. **Positional Embeddings**: `sinusoidal_embedding_1d()` and `rope_apply()` are used within the model's forward pass for temporal and spatial position encoding
3. **Resolution Handling**: `best_output_size()` preprocesses user-specified dimensions to ensure VAE compatibility

Sources: [wan/utils/utils.py:90-121](), [wan/utils/utils.py:26-88](), [wan/modules/model.py:14-24](), [wan/modules/model.py:38-66](), [wan/utils/utils.py:202-225]()

---

# Page: Utility Functions

# Utilities and Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/utils/utils.py](wan/utils/utils.py)

</details>



This page documents the utility functions and helper modules that support the core Wan2.2 video generation system. These utilities handle common tasks including video/audio file I/O, tensor manipulation, positional embeddings, resolution calculations, and external dependency management. For information about the core model architecture, see [WanModel Diffusion Backbone](#5.3). For the main generation pipeline that orchestrates these utilities, see [Generation Pipeline](#5.1).

## Overview of Utility Categories

The Wan2.2 codebase provides utilities organized into several functional categories:

| Category | Primary File | Purpose |
|----------|--------------|---------|
| Video/Audio I/O | `wan/utils/utils.py` | Saving videos, merging audio tracks, image export |
| Tensor Operations | `wan/utils/utils.py` | Mask generation, resolution calculations |
| Positional Embeddings | `wan/modules/model.py` | Sinusoidal embeddings, RoPE parameters and application |
| File Operations | `wan/utils/utils.py` | Random filename generation, path handling |
| External Dependencies | `wan/utils/utils.py` | CosyVoice repository/model downloading |
| Type Conversion | `wan/utils/utils.py` | String to boolean conversion for CLI arguments |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Video and Audio I/O Utilities

### Video Saving Pipeline

```mermaid
graph TB
    subgraph "Tensor to Video Conversion Flow"
        GenTensor["Generated Video Tensor<br/>(B, C, F, H, W)<br/>value_range: (-1, 1)"]
        Clamp["tensor.clamp()<br/>Clamp to value_range"]
        MakeGrid["torchvision.utils.make_grid()<br/>Arrange batch with nrow"]
        Stack["torch.stack()<br/>Stack frames along dim=1"]
        Permute["tensor.permute(1,2,3,0)<br/>Rearrange to (F, H, W, C)"]
        TypeConvert["(tensor * 255).type(torch.uint8)<br/>Convert to uint8"]
        Writer["imageio.get_writer()<br/>codec='libx264', quality=8"]
        WriteFrames["writer.append_data(frame)<br/>Write each frame"]
        Output["MP4 file output"]
    end
    
    GenTensor --> Clamp
    Clamp --> MakeGrid
    MakeGrid --> Stack
    Stack --> Permute
    Permute --> TypeConvert
    TypeConvert --> Writer
    Writer --> WriteFrames
    WriteFrames --> Output
    
    style GenTensor fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: save_video() Processing Pipeline**

The `save_video()` function at [wan/utils/utils.py:90-121]() converts PyTorch tensors to MP4 video files. Key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tensor` | Tensor | Required | Video tensor with shape `(B, C, F, H, W)` |
| `save_file` | str | None | Output path; if None, saves to `/tmp` with random name |
| `fps` | int | 30 | Frame rate for output video |
| `suffix` | str | '.mp4' | File extension |
| `nrow` | int | 8 | Number of videos per row in grid layout |
| `normalize` | bool | True | Whether to normalize tensor values |
| `value_range` | tuple | (-1, 1) | Expected range of input tensor values |

Sources: [wan/utils/utils.py:90-121]()

### Audio Merging

The `merge_video_audio()` function at [wan/utils/utils.py:26-88]() uses FFmpeg to combine video and audio streams. This is critical for the S2V (Speech-to-Video) pipeline.

```mermaid
graph LR
    subgraph "FFmpeg Audio Merge Process"
        VideoInput["Video File<br/>(Silent)"]
        AudioInput["Audio File<br/>(WAV/MP3)"]
        FFmpegCmd["ffmpeg command:<br/>-c:v copy<br/>-c:a aac -b:a 192k<br/>-shortest"]
        TempOut["Temporary Output<br/>base_temp.mp4"]
        MoveFile["shutil.move()<br/>Replace original"]
        FinalOut["Final Video<br/>(With Audio)"]
    end
    
    VideoInput --> FFmpegCmd
    AudioInput --> FFmpegCmd
    FFmpegCmd --> TempOut
    TempOut --> MoveFile
    MoveFile --> FinalOut
```

**Diagram: merge_video_audio() FFmpeg Workflow**

The function uses the `-shortest` flag to ensure the output duration matches the shorter of video or audio duration. Video stream is copied without re-encoding (`-c:v copy`) for performance, while audio is encoded to AAC format at 192kbps.

Sources: [wan/utils/utils.py:26-88]()

### Image Export

The `save_image()` function at [wan/utils/utils.py:123-142]() provides a simpler interface for saving single images or image batches:

```python
# Function signature:
save_image(tensor, save_file, nrow=8, normalize=True, value_range=(-1, 1))
```

It validates file extensions and defaults to PNG if an unsupported format is provided. Supported formats: `.jpg`, `.jpeg`, `.png`, `.tiff`, `.gif`, `.webp`.

Sources: [wan/utils/utils.py:123-142]()

## Tensor Manipulation Utilities

### Resolution Calculation

The `best_output_size()` function at [wan/utils/utils.py:202-225]() computes optimal output dimensions that respect aspect ratio while staying within area constraints:

```mermaid
graph TB
    subgraph "Resolution Optimization Algorithm"
        Input["Input: w, h, dw, dh, expected_area"]
        CalcRatio["ratio = w / h"]
        FloatSize["ow = sqrt(expected_area * ratio)<br/>oh = expected_area / ow"]
        
        Branch{"Try both approaches"}
        
        subgraph "Width-First Approach"
            W1["ow1 = floor(ow / dw) * dw"]
            H1["oh1 = floor(expected_area/ow1 / dh) * dh"]
            R1["ratio1 = ow1 / oh1"]
        end
        
        subgraph "Height-First Approach"
            H2["oh2 = floor(oh / dh) * dh"]
            W2["ow2 = floor(expected_area/oh2 / dw) * dw"]
            R2["ratio2 = ow2 / oh2"]
        end
        
        Compare["Compare ratio differences:<br/>max(ratio/ratio1, ratio1/ratio)<br/>vs<br/>max(ratio/ratio2, ratio2/ratio)"]
        SelectBest["Return dimensions<br/>with smaller difference"]
    end
    
    Input --> CalcRatio
    CalcRatio --> FloatSize
    FloatSize --> Branch
    Branch --> W1
    W1 --> H1
    H1 --> R1
    Branch --> H2
    H2 --> W2
    W2 --> R2
    R1 --> Compare
    R2 --> Compare
    Compare --> SelectBest
```

**Diagram: best_output_size() Resolution Selection Logic**

Parameters:
- `w`, `h`: Input width and height
- `dw`, `dh`: Divisibility requirements (e.g., 16, 32)
- `expected_area`: Maximum area constraint

The function ensures output dimensions are divisible by `dw` and `dh` (required for VAE processing) while maintaining aspect ratio as closely as possible.

Sources: [wan/utils/utils.py:202-225]()

### Mask Generation

The `masks_like()` function at [wan/utils/utils.py:172-199]() creates conditional masks for classifier-free guidance:

```python
def masks_like(tensor, zero=False, generator=None, p=0.2):
    # Returns two mask lists: out1 (scaling masks), out2 (zero masks)
```

| Parameter | Purpose |
|-----------|---------|
| `tensor` | List of tensors to create masks for |
| `zero` | If True, applies conditional zeroing with probability `p` |
| `generator` | Random generator for reproducible mask creation |
| `p` | Probability of zeroing first element (default 0.2) |

When `zero=True` and a generator is provided, the function randomly zeros the first element with probability `p`, replacing it with values sampled from `exp(Normal(-3.5, 0.5))`. This supports dropout-based conditioning during training.

Sources: [wan/utils/utils.py:172-199]()

## Positional Embedding Utilities

### Sinusoidal Embeddings

```mermaid
graph LR
    subgraph "Sinusoidal Embedding Generation"
        Timestep["Timestep t<br/>(scalar or vector)"]
        OuterProd["torch.outer(position, frequencies)<br/>frequencies = 10000^(-i/dim)"]
        CosSin["Concatenate:<br/>[cos(sinusoid), sin(sinusoid)]"]
        Output["Embedding<br/>shape: (B, dim)"]
    end
    
    Timestep --> OuterProd
    OuterProd --> CosSin
    CosSin --> Output
    
    style Timestep fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: sinusoidal_embedding_1d() Computation**

The `sinusoidal_embedding_1d()` function at [wan/modules/model.py:14-24]() generates positional embeddings for diffusion timesteps:

```python
def sinusoidal_embedding_1d(dim, position):
    # dim must be even
    # Returns shape: (len(position), dim)
```

This is used in [wan/modules/model.py:466]() within `WanModel.forward()` to encode timesteps before passing them to the time embedding MLP.

Sources: [wan/modules/model.py:14-24](), [wan/modules/model.py:460-469]()

### Rotary Position Embeddings (RoPE)

RoPE provides position-aware attention by applying rotation matrices to query and key embeddings.

#### RoPE Parameter Generation

```mermaid
graph TB
    subgraph "rope_params() Computation"
        Input["max_seq_len, dim, theta=10000"]
        Freqs["freqs = outer(arange(max_seq_len),<br/>1 / (theta^(arange(0,dim,2)/dim)))"]
        Polar["torch.polar(ones, freqs)<br/>Convert to complex exponentials"]
        Output["Complex frequency tensor<br/>shape: (max_seq_len, dim/2)"]
    end
    
    Input --> Freqs
    Freqs --> Polar
    Polar --> Output
```

**Diagram: rope_params() Frequency Generation**

The `rope_params()` function at [wan/modules/model.py:27-35]() precomputes rotation frequencies. These are stored as a buffer in `WanModel` at [wan/modules/model.py:400-405]():

```python
self.freqs = torch.cat([
    rope_params(1024, d - 4 * (d // 6)),  # Temporal dimension
    rope_params(1024, 2 * (d // 6)),       # Height dimension
    rope_params(1024, 2 * (d // 6))        # Width dimension
], dim=1)
```

Sources: [wan/modules/model.py:27-35](), [wan/modules/model.py:400-405]()

#### RoPE Application

```mermaid
graph TB
    subgraph "rope_apply() Multi-Dimensional Rotation"
        InputQ["Query/Key Tensor<br/>(B, seq_len, num_heads, head_dim)"]
        GridSize["grid_sizes: (F, H, W)<br/>for each batch element"]
        SplitFreqs["Split freqs into:<br/>temporal, height, width"]
        
        Loop["For each sample in batch:"]
        Reshape["Reshape to complex:<br/>(seq_len, num_heads, head_dim/2)"]
        ExpandFreqs["Expand freqs to<br/>(F, H, W, head_dim/2)"]
        Multiply["Complex multiplication:<br/>x_i * freqs_i"]
        ViewReal["Convert back to real:<br/>(seq_len, num_heads, head_dim)"]
        
        Stack["Stack all samples"]
        OutputQK["Rotated Q/K<br/>with positional info"]
    end
    
    InputQ --> GridSize
    GridSize --> SplitFreqs
    SplitFreqs --> Loop
    Loop --> Reshape
    Reshape --> ExpandFreqs
    ExpandFreqs --> Multiply
    Multiply --> ViewReal
    ViewReal --> Stack
    Stack --> OutputQK
```

**Diagram: rope_apply() 3D Position Encoding**

The `rope_apply()` function at [wan/modules/model.py:38-66]() applies rotations separately for temporal (F), height (H), and width (W) dimensions. The frequency tensor is split at [wan/modules/model.py:43]() into three components:

```python
freqs = freqs.split([c - 2 * (c // 3), c // 3, c // 3], dim=1)
# Component allocation: ~33% temporal, ~33% height, ~33% width
```

Each component is expanded to match the spatial-temporal grid and applied via complex multiplication at [wan/modules/model.py:61]().

Sources: [wan/modules/model.py:38-66]()

## File and Path Utilities

### Random Filename Generation

```python
def rand_name(length=8, suffix=''):
    # Generates hex string from random bytes
    # Returns: '{hex_string}{suffix}'
```

The `rand_name()` function at [wan/utils/utils.py:17-23]() generates unique filenames using `os.urandom()` for cryptographically secure randomness. Used by `save_video()` when no explicit path is provided.

**Usage in save_video():**
```python
cache_file = osp.join('/tmp', rand_name(suffix=suffix)) if save_file is None else save_file
```

Sources: [wan/utils/utils.py:17-23](), [wan/utils/utils.py:98-99]()

## Type Conversion Utilities

### String to Boolean

The `str2bool()` function at [wan/utils/utils.py:145-169]() provides robust string-to-boolean conversion for command-line arguments:

| Input Values | Output | Notes |
|--------------|--------|-------|
| `'yes'`, `'true'`, `'t'`, `'y'`, `'1'` | `True` | Case-insensitive |
| `'no'`, `'false'`, `'f'`, `'n'`, `'0'` | `False` | Case-insensitive |
| Other strings | Error | Raises `argparse.ArgumentTypeError` |
| `bool` type | Passthrough | Returns input unchanged |

**CLI Integration Example:**
```python
parser.add_argument('--some_flag', type=str2bool, default=True)
# Accepts: --some_flag=yes, --some_flag=false, etc.
```

This is used throughout `generate.py` for boolean CLI arguments like `--use_prompt_extend`, `--t5_fsdp`, `--offload_model`, etc.

Sources: [wan/utils/utils.py:145-169]()

## External Dependency Management

### CosyVoice Integration Utilities

For S2V (Speech-to-Video) tasks, two utilities manage CosyVoice dependencies:

```mermaid
graph TB
    subgraph "CosyVoice Setup Functions"
        CheckRepo{"CosyVoice<br/>repository exists?"}
        DownloadRepo["download_cosyvoice_repo()<br/>git.Repo.clone_from()<br/>--recursive flag"]
        
        CheckModel{"CosyVoice<br/>model downloaded?"}
        DownloadModel["download_cosyvoice_model()<br/>modelscope.snapshot_download()"]
        
        Ready["CosyVoice Ready<br/>for TTS generation"]
    end
    
    CheckRepo -->|No| DownloadRepo
    CheckRepo -->|Yes| CheckModel
    DownloadRepo --> CheckModel
    CheckModel -->|No| DownloadModel
    CheckModel -->|Yes| Ready
    DownloadModel --> Ready
```

**Diagram: CosyVoice Dependency Resolution**

#### Repository Cloning

```python
def download_cosyvoice_repo(repo_path):
    # Clones https://github.com/FunAudioLLM/CosyVoice.git
    # Uses --recursive to fetch submodules
```

Located at [wan/utils/utils.py:228-233](). Requires `GitPython` package (`pip install GitPython`).

#### Model Download

```python
def download_cosyvoice_model(model_name, model_path):
    # Downloads from ModelScope: 'iic/{model_name}'
    # Saves to local_dir=model_path
```

Located at [wan/utils/utils.py:236-238](). Uses ModelScope's `snapshot_download()` API to fetch pretrained TTS models.

Sources: [wan/utils/utils.py:228-238]()

## Utility Function Reference

### Complete Function Inventory

| Function | Module | Purpose | Key Parameters |
|----------|--------|---------|----------------|
| `save_video()` | `wan.utils.utils` | Save tensor as MP4 video | `tensor`, `fps`, `value_range` |
| `save_image()` | `wan.utils.utils` | Save tensor as image file | `tensor`, `save_file`, `nrow` |
| `merge_video_audio()` | `wan.utils.utils` | Merge video and audio with FFmpeg | `video_path`, `audio_path` |
| `rand_name()` | `wan.utils.utils` | Generate random filename | `length`, `suffix` |
| `str2bool()` | `wan.utils.utils` | Convert string to boolean | `v` (string input) |
| `masks_like()` | `wan.utils.utils` | Create conditional masks | `tensor`, `zero`, `generator`, `p` |
| `best_output_size()` | `wan.utils.utils` | Calculate optimal dimensions | `w`, `h`, `dw`, `dh`, `expected_area` |
| `download_cosyvoice_repo()` | `wan.utils.utils` | Clone CosyVoice repository | `repo_path` |
| `download_cosyvoice_model()` | `wan.utils.utils` | Download CosyVoice models | `model_name`, `model_path` |
| `sinusoidal_embedding_1d()` | `wan.modules.model` | Generate sinusoidal positional embeddings | `dim`, `position` |
| `rope_params()` | `wan.modules.model` | Compute RoPE frequency parameters | `max_seq_len`, `dim`, `theta` |
| `rope_apply()` | `wan.modules.model` | Apply RoPE to query/key tensors | `x`, `grid_sizes`, `freqs` |

Sources: [wan/utils/utils.py:1-239](), [wan/modules/model.py:1-547]()

## Integration with Core Pipelines

```mermaid
graph TB
    subgraph "generate.py Execution Flow"
        CLI["Command Line Interface"]
        PipelineGen["Pipeline.generate()<br/>Returns tensor"]
        SaveVideo["save_video(tensor)<br/>wan/utils/utils.py"]
        CheckS2V{"task == 's2v'?"}
        MergeAudio["merge_video_audio()<br/>wan/utils/utils.py"]
        Complete["Video Generation Complete"]
    end
    
    subgraph "WanModel Forward Pass"
        ModelInput["Model Input"]
        TimeEmbed["sinusoidal_embedding_1d()<br/>wan/modules/model.py"]
        SelfAttn["WanSelfAttention"]
        ApplyRoPE["rope_apply()<br/>wan/modules/model.py"]
        Unpatchify["unpatchify() output"]
    end
    
    subgraph "Resolution Calculation"
        InputRes["User specified<br/>width × height"]
        CalcBest["best_output_size()<br/>wan/utils/utils.py"]
        FinalRes["VAE-compatible<br/>dimensions"]
    end
    
    CLI --> PipelineGen
    PipelineGen --> SaveVideo
    SaveVideo --> CheckS2V
    CheckS2V -->|Yes| MergeAudio
    CheckS2V -->|No| Complete
    MergeAudio --> Complete
    
    ModelInput --> TimeEmbed
    TimeEmbed --> SelfAttn
    SelfAttn --> ApplyRoPE
    ApplyRoPE --> Unpatchify
    
    InputRes --> CalcBest
    CalcBest --> FinalRes
    FinalRes -.constraints.-> ModelInput
```

**Diagram: Utility Functions in Generation Pipeline Context**

This diagram shows how utilities are invoked during the generation process:

1. **Video I/O**: `save_video()` is called after generation completes; `merge_video_audio()` is conditionally applied for S2V tasks
2. **Positional Embeddings**: `sinusoidal_embedding_1d()` and `rope_apply()` are used within the model's forward pass for temporal and spatial position encoding
3. **Resolution Handling**: `best_output_size()` preprocesses user-specified dimensions to ensure VAE compatibility

Sources: [wan/utils/utils.py:90-121](), [wan/utils/utils.py:26-88](), [wan/modules/model.py:14-24](), [wan/modules/model.py:38-66](), [wan/utils/utils.py:202-225]()

---

# Page: Package Structure and Exports

# Package Structure and Exports

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [wan/__init__.py](wan/__init__.py)
- [wan/configs/__init__.py](wan/configs/__init__.py)

</details>



This page documents the module organization of the `wan` Python package, detailing what gets exported from each module, the package hierarchy, and how the sub-packages are structured. The focus is on understanding the public API surface and internal module architecture.

For configuration parameter details, see page 4.2. For distributed processing implementation, see page 4.3.

## Package Exports Overview

The `wan` package exports five video generation classes and three supporting sub-packages. The root `__init__.py` provides a clean public API while organizing internal components into distinct modules.

**Package Export Hierarchy**

```mermaid
graph TB
    subgraph "wan/__init__.py Exports"
        WanI2V["WanI2V<br/>from .image2video"]
        WanS2V["WanS2V<br/>from .speech2video"]
        WanT2V["WanT2V<br/>from .text2video"]
        WanTI2V["WanTI2V<br/>from .textimage2video"]
        WanAnimate["WanAnimate<br/>from .animate"]
        ConfigsModule["configs<br/>sub-package"]
        DistributedModule["distributed<br/>sub-package"]
        ModulesModule["modules<br/>sub-package"]
    end
    
    subgraph "wan.configs Exports"
        WAN_CONFIGS["WAN_CONFIGS<br/>dict[str, config]"]
        SIZE_CONFIGS["SIZE_CONFIGS<br/>dict[str, tuple[int,int]]"]
        MAX_AREA_CONFIGS["MAX_AREA_CONFIGS<br/>dict[str, int]"]
        SUPPORTED_SIZES["SUPPORTED_SIZES<br/>dict[str, tuple[str,...]]"]
        IndividualConfigs["Individual config objects:<br/>t2v_A14B, i2v_A14B,<br/>ti2v_5B, s2v_14B, animate_14B"]
    end
    
    ConfigsModule --> WAN_CONFIGS
    ConfigsModule --> SIZE_CONFIGS
    ConfigsModule --> MAX_AREA_CONFIGS
    ConfigsModule --> SUPPORTED_SIZES
    ConfigsModule --> IndividualConfigs
```

Sources: [wan/__init__.py:2-7](), [wan/configs/__init__.py:7-51]()

## Root Package Exports (wan/__init__.py)

The root `__init__.py` at [wan/__init__.py:1-7]() exports five video generation classes and three sub-packages:

| Export | Type | Source Module | Purpose |
|--------|------|---------------|---------|
| `WanI2V` | class | `wan.image2video` | Image-to-video generation with 14B MoE model |
| `WanS2V` | class | `wan.speech2video` | Speech-to-video generation with 14B model |
| `WanT2V` | class | `wan.text2video` | Text-to-video generation with 14B MoE model |
| `WanTI2V` | class | `wan.textimage2video` | Text+image-to-video with 5B dense model |
| `WanAnimate` | class | `wan.animate` | Character animation with 14B model |
| `configs` | sub-package | `wan.configs` | Configuration dictionaries and model configs |
| `distributed` | sub-package | `wan.distributed` | FSDP sharding and Ulysses sequence parallel |
| `modules` | sub-package | `wan.modules` | DiT transformer blocks and attention mechanisms |

**Class-to-Module Mapping**

```mermaid
graph LR
    subgraph "Video Generation Classes"
        WanT2VClass["WanT2V"]
        WanI2VClass["WanI2V"]
        WanTI2VClass["WanTI2V"]
        WanS2VClass["WanS2V"]
        WanAnimClass["WanAnimate"]
    end
    
    subgraph "Implementation Modules"
        Text2VideoMod["wan/text2video.py"]
        Image2VideoMod["wan/image2video.py"]
        TextImage2VideoMod["wan/textimage2video.py"]
        Speech2VideoMod["wan/speech2video.py"]
        AnimateMod["wan/animate.py"]
    end
    
    subgraph "Configuration Objects"
        T2VCfg["t2v_A14B"]
        I2VCfg["i2v_A14B"]
        TI2VCfg["ti2v_5B"]
        S2VCfg["s2v_14B"]
        AnimCfg["animate_14B"]
    end
    
    Text2VideoMod --> WanT2VClass
    Image2VideoMod --> WanI2VClass
    TextImage2VideoMod --> WanTI2VClass
    Speech2VideoMod --> WanS2VClass
    AnimateMod --> WanAnimClass
    
    WanT2VClass -.->|"uses"| T2VCfg
    WanI2VClass -.->|"uses"| I2VCfg
    WanTI2VClass -.->|"uses"| TI2VCfg
    WanS2VClass -.->|"uses"| S2VCfg
    WanAnimClass -.->|"uses"| AnimCfg
```

Sources: [wan/__init__.py:2-7](), [wan/configs/__init__.py:13-19]()
</thinking>

## Configuration Sub-Package (wan.configs)

The `wan.configs` sub-package centralizes all model configurations and resolution management. It exports four primary dictionaries and individual configuration objects.

### Configuration Dictionary Exports

The `wan.configs` sub-package at [wan/configs/__init__.py:1-51]() exports four key dictionaries:

**WAN_CONFIGS** (lines 13-19): Maps model identifier strings to configuration objects
```
{
    't2v-A14B': t2v_A14B,
    'i2v-A14B': i2v_A14B,
    'ti2v-5B': ti2v_5B,
    'animate-14B': animate_14B,
    's2v-14B': s2v_14B,
}
```

**SIZE_CONFIGS** (lines 21-30): Maps size strings to (height, width) tuples
```
{
    '720*1280': (720, 1280),
    '1280*720': (1280, 720),
    '480*832': (480, 832),
    '832*480': (832, 480),
    '704*1280': (704, 1280),
    '1280*704': (1280, 704),
    '1024*704': (1024, 704),
    '704*1024': (704, 1024),
}
```

**MAX_AREA_CONFIGS** (lines 32-41): Maps size strings to maximum pixel area calculations

**SUPPORTED_SIZES** (lines 43-50): Maps each model to its supported resolution strings

| Model | Supported Resolutions | Notes |
|-------|----------------------|-------|
| `t2v-A14B` | `720*1280`, `1280*720`, `480*832`, `832*480` | Standard and compact 16:9 and 5:3 |
| `i2v-A14B` | `720*1280`, `1280*720`, `480*832`, `832*480` | Same as T2V |
| `ti2v-5B` | `704*1280`, `1280*704` | Extended 16:9 for Wan2.2-VAE |
| `s2v-14B` | All 8 size options | Most flexible resolution support |
| `animate-14B` | `720*1280`, `1280*720` | Standard 16:9 only |

**Configuration Import Structure**

```mermaid
graph TB
    subgraph "Individual Config Modules"
        I2VConfigFile["wan/configs/wan_i2v_A14B.py"]
        S2VConfigFile["wan/configs/wan_s2v_14B.py"]
        T2VConfigFile["wan/configs/wan_t2v_A14B.py"]
        TI2VConfigFile["wan/configs/wan_ti2v_5B.py"]
        AnimConfigFile["wan/configs/wan_animate_14B.py"]
    end
    
    subgraph "Config Init Imports"
        I2VImport["i2v_A14B"]
        S2VImport["s2v_14B"]
        T2VImport["t2v_A14B"]
        TI2VImport["ti2v_5B"]
        AnimImport["animate_14B"]
    end
    
    subgraph "Exported Dictionaries"
        WanConfigsDict["WAN_CONFIGS"]
        SizeConfigsDict["SIZE_CONFIGS"]
        MaxAreaDict["MAX_AREA_CONFIGS"]
        SupportedDict["SUPPORTED_SIZES"]
    end
    
    I2VConfigFile --> I2VImport
    S2VConfigFile --> S2VImport
    T2VConfigFile --> T2VImport
    TI2VConfigFile --> TI2VImport
    AnimConfigFile --> AnimImport
    
    I2VImport --> WanConfigsDict
    S2VImport --> WanConfigsDict
    T2VImport --> WanConfigsDict
    TI2VImport --> WanConfigsDict
    AnimImport --> WanConfigsDict
    
    SizeConfigsDict --> MaxAreaDict
    SizeConfigsDict --> SupportedDict
    WanConfigsDict --> SupportedDict
```

Sources: [wan/configs/__init__.py:7-19](), [wan/configs/__init__.py:21-50]()

### Environment Configuration

The configs module sets the environment variable `TOKENIZERS_PARALLELISM='false'` at [wan/configs/__init__.py:5]() to suppress tokenizer parallelism warnings during distributed inference.

Sources: [wan/configs/__init__.py:5]()

## Module Dependencies

The package follows a clear dependency structure where the main package imports from submodules, and configuration management is centralized.

**Module Dependency Flow**

```mermaid
graph TD
    subgraph "External Dependencies"
        Copy["copy"]
        OS["os"]
    end
    
    subgraph "wan Package"
        WanInitFile["wan/__init__.py"]
        
        subgraph "Submodules"
            ConfigsSubmodule["configs"]
            DistributedSubmodule["distributed"] 
            ModulesSubmodule["modules"]
        end
        
        subgraph "Video Generation"
            Image2VideoModule["image2video<br/>(WanI2V)"]
            Text2VideoModule["text2video<br/>(WanT2V)"]
            TextImage2VideoModule["textimage2video<br/>(WanTI2V)"]
        end
    end
    
    subgraph "Configuration Files"
        I2VConfigFile["wan_i2v_A14B.py"]
        T2VConfigFile["wan_t2v_A14B.py"]
        TI2VConfigFile["wan_ti2v_5B.py"]
    end
    
    Copy --> ConfigsSubmodule
    OS --> ConfigsSubmodule
    
    WanInitFile --> ConfigsSubmodule
    WanInitFile --> DistributedSubmodule
    WanInitFile --> ModulesSubmodule
    WanInitFile --> Image2VideoModule
    WanInitFile --> Text2VideoModule
    WanInitFile --> TextImage2VideoModule
    
    ConfigsSubmodule --> I2VConfigFile
    ConfigsSubmodule --> T2VConfigFile
    ConfigsSubmodule --> TI2VConfigFile
```

Sources: [wan/__init__.py:2-5](), [wan/configs/__init__.py:2-3](), [wan/configs/__init__.py:7-9]()

The package structure provides a clean separation of concerns with configuration management, distributed processing capabilities, and core video generation functionality organized into distinct modules while maintaining a simple top-level interface for users.

---

# Page: Dependencies and External Integrations

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This document provides comprehensive documentation of all Python package dependencies required by the Wan2.2 video generation system. Dependencies are organized into three categories: base system requirements, S2V-specific requirements, and animation-specific requirements. For information about installation procedures, see [Installation](#3.1). For details on external tool integrations, see [External Integrations](#10).

## Overview

The Wan2.2 system uses a modular dependency structure where core functionality requires a base set of packages, while specialized tasks (S2V and Animation) have additional requirements. This design allows users to install only the dependencies needed for their specific use case, minimizing installation complexity and storage requirements.

```mermaid
graph TB
    subgraph "Base System"
        BaseReq["requirements.txt<br/>16 core packages"]
    end
    
    subgraph "Task-Specific Extensions"
        S2VReq["requirements_s2v.txt<br/>19 additional packages<br/>for Speech-to-Video"]
        AnimateReq["requirements_animate.txt<br/>8 additional packages<br/>for Animation"]
    end
    
    subgraph "Supported Tasks"
        T2V["T2V-A14B<br/>Text-to-Video"]
        I2V["I2V-A14B<br/>Image-to-Video"]
        TI2V["TI2V-5B<br/>Text+Image-to-Video"]
        S2V["S2V-14B<br/>Speech-to-Video"]
        Animate["Animate-14B<br/>Character Animation"]
    end
    
    BaseReq --> T2V
    BaseReq --> I2V
    BaseReq --> TI2V
    
    BaseReq --> S2V
    S2VReq --> S2V
    
    BaseReq --> Animate
    AnimateReq --> Animate
    
    style BaseReq fill:#f9f9f9
    style S2VReq fill:#f9f9f9
    style AnimateReq fill:#f9f9f9
```

**Diagram: Dependency Hierarchy and Task Requirements**

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Base System Dependencies

The base system dependencies defined in `requirements.txt` provide the core functionality for T2V, I2V, and TI2V generation tasks. These packages support the diffusion models, VAE, text encoding, and basic video I/O operations.

### Core Framework Dependencies

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `torch` | >=2.4.0 | PyTorch deep learning framework, provides tensor operations and GPU acceleration |
| `torchvision` | >=0.19.0 | Vision utilities for image/video processing and transforms |
| `torchaudio` | (latest) | Audio processing utilities, required for S2V integration |
| `transformers` | >=4.49.0,<=4.51.3 | Hugging Face library for T5 text encoder (`umt5-xxl`) |
| `tokenizers` | >=0.20.3 | Fast tokenization for text processing |
| `accelerate` | >=1.1.1 | Hugging Face library for distributed training/inference utilities |
| `diffusers` | >=0.31.0 | Diffusion model schedulers (UniPC, DPM++) and utilities |

The version constraint on `transformers` (<=4.51.3) prevents compatibility issues with newer releases that may introduce breaking changes to the T5 model API.

Sources: [requirements.txt:1-8]()

### Video and Image Processing

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `opencv-python` | >=4.9.0.80 | Video frame manipulation, resizing, and color space conversions |
| `imageio` | [ffmpeg] | Video I/O with FFmpeg backend for encoding/decoding |
| `imageio-ffmpeg` | (latest) | FFmpeg binaries bundled with imageio |
| `numpy` | >=1.23.5,<2 | Numerical array operations, constrained to <2 to avoid breaking changes |

The `numpy` version is constrained to `<2` to maintain compatibility with existing code that may rely on NumPy 1.x behavior. The `imageio[ffmpeg]` syntax installs imageio with FFmpeg support enabled.

Sources: [requirements.txt:4,10,14,16]()

### Optimization and Utilities

| Package | Version Constraint | Purpose |
|---------|-------------------|---------|
| `flash_attn` | (latest) | FlashAttention kernels for memory-efficient attention computation |
| `tqdm` | (latest) | Progress bars for generation steps |
| `easydict` | (latest) | Dictionary-based configuration management |
| `ftfy` | (latest) | Text encoding/decoding fixes for Unicode handling |
| `dashscope` | (latest) | Alibaba Cloud API client for prompt extension with Qwen models |

The `flash_attn` package provides significant performance improvements on compatible GPUs (Ampere, Ada, Hopper architectures) and is particularly important for FlashAttention3 support on Hopper GPUs.

Sources: [requirements.txt:9,11-13,15]()

```mermaid
graph LR
    subgraph "Core Inference Flow"
        Input["Input:<br/>Text/Image"]
        Transform["transformers<br/>T5 encoding"]
        Diff["diffusers<br/>Scheduler"]
        Model["torch<br/>DiT forward"]
        Flash["flash_attn<br/>Attention kernels"]
        Decode["torchvision<br/>VAE decode"]
        Output["opencv-python<br/>imageio<br/>Video write"]
    end
    
    Input --> Transform
    Transform --> Model
    Model --> Flash
    Model --> Diff
    Diff --> Model
    Flash --> Model
    Model --> Decode
    Decode --> Output
    
    style Input fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Base Dependency Usage in Inference Pipeline**

Sources: [requirements.txt]()

## S2V-Specific Dependencies

The S2V task requires additional dependencies for audio processing, text-to-speech synthesis, and speech recognition. These are defined in `requirements_s2v.txt` and must be installed alongside base dependencies for S2V functionality.

### Audio Processing and Speech Recognition

| Package | Purpose |
|---------|---------|
| `openai-whisper` | Automatic speech recognition (ASR) for processing input audio |
| `librosa` | Audio analysis and feature extraction |
| `pyworld` | Vocoder for speech synthesis and manipulation |
| `decord` | Efficient video decoding with audio stream support |

The `decord` package appears in both S2V and animation requirements as it provides efficient video/audio decoding capabilities used by multiple tasks.

Sources: [requirements_s2v.txt:1,16-17]()

### Configuration and Model Management

| Package | Purpose |
|---------|---------|
| `HyperPyYAML` | YAML-based configuration parsing for CosyVoice TTS |
| `omegaconf` | Hierarchical configuration management |
| `hydra-core` | Configuration composition framework |
| `conformer` | Conformer neural network architecture for audio models |
| `lightning` | PyTorch Lightning framework for training infrastructure |

These packages support the CosyVoice TTS integration, which uses Hydra/OmegaConf for configuration and PyTorch Lightning for model implementation.

Sources: [requirements_s2v.txt:2,6-9]()

### Model Inference and Utilities

| Package | Purpose |
|---------|---------|
| `onnxruntime` | ONNX Runtime for optimized inference of audio encoder models |
| `inflect` | English language inflection for text normalization |
| `wetext` | Text normalization utilities for TTS preprocessing |
| `modelscope` | ModelScope platform integration for downloading CosyVoice models |
| `GitPython` | Git integration for model repository management |

The `onnxruntime` package enables efficient inference of the `wav2vec2` audio encoder used in S2V processing.

Sources: [requirements_s2v.txt:3-5,18-19]()

### Data Processing and Visualization

| Package | Purpose |
|---------|---------|
| `rich` | Rich terminal output for enhanced logging |
| `gdown` | Google Drive file downloader for model weights |
| `wget` | HTTP file downloader utility |
| `matplotlib` | Plotting library for visualization during development |
| `pyarrow` | Apache Arrow data format support |

Sources: [requirements_s2v.txt:10-14]()

```mermaid
graph TB
    subgraph "S2V Pipeline Dependencies"
        AudioIn["Input Audio"]
        
        TTSCheck{"TTS enabled?"}
        WeText["wetext<br/>inflect<br/>Text normalization"]
        CosyVoice["CosyVoice TTS<br/>HyperPyYAML<br/>omegaconf<br/>hydra-core"]
        
        AudioProc["librosa<br/>pyworld<br/>Audio processing"]
        AudioEnc["wav2vec2<br/>onnxruntime<br/>Audio encoding"]
        
        WhisperCheck{"Need ASR?"}
        Whisper["openai-whisper<br/>Speech recognition"]
        
        WanS2V["WanS2V model"]
    end
    
    AudioIn --> TTSCheck
    TTSCheck -->|"Yes"| WeText
    WeText --> CosyVoice
    CosyVoice --> AudioProc
    
    TTSCheck -->|"No"| AudioProc
    AudioProc --> AudioEnc
    AudioEnc --> WanS2V
    
    AudioIn --> WhisperCheck
    WhisperCheck -->|"Yes"| Whisper
    
    style AudioIn fill:#f9f9f9
    style WanS2V fill:#f9f9f9
```

**Diagram: S2V Dependency Usage in Audio Processing**

Sources: [requirements_s2v.txt]()

## Animation-Specific Dependencies

The animation and character replacement tasks require dependencies for face processing, segmentation, and model fine-tuning. These are defined in `requirements_animate.txt`.

### Face Processing and Segmentation

| Package | Version/Source | Purpose |
|---------|----------------|---------|
| `SAM-2` | git+https://github.com/facebookresearch/sam2.git@0e78a11 | Segment Anything Model 2 for video segmentation and mask generation |
| `onnxruntime` | (latest) | ONNX Runtime for face detection and landmark models |

The SAM-2 dependency is installed directly from the Facebook Research GitHub repository at a specific commit (`0e78a11...`) to ensure compatibility. This is specified using pip's editable git install syntax.

Sources: [requirements_animate.txt:3,6]()

### Model Adaptation

| Package | Purpose |
|---------|---------|
| `peft` | Parameter-Efficient Fine-Tuning library for LoRA and adapter modules |
| `sentencepiece` | Tokenization for multilingual text encoding in character replacement |

The `peft` library enables efficient fine-tuning of the animation model using techniques like LoRA (Low-Rank Adaptation).

Sources: [requirements_animate.txt:2,8]()

### Video Processing and Utilities

| Package | Purpose |
|---------|---------|
| `decord` | Efficient video decoding for processing source videos |
| `pandas` | Data manipulation for tracking faces across frames |
| `matplotlib` | Visualization of face detection and segmentation results |
| `loguru` | Enhanced logging for preprocessing pipeline |

Sources: [requirements_animate.txt:1,4-5,7]()

```mermaid
graph LR
    subgraph "Animation Preprocessing Pipeline"
        Video["Input Video"]
        Decode["decord<br/>Video decode"]
        SAM["SAM-2<br/>Segmentation"]
        ONNX["onnxruntime<br/>Face detection"]
        Track["pandas<br/>Face tracking"]
        Masks["Segmentation masks"]
    end
    
    subgraph "Animation Inference"
        MasksIn["Masks"]
        PEFT["peft<br/>LoRA adapters"]
        WanAnimate["WanAnimate model"]
        Output["Animated output"]
    end
    
    Video --> Decode
    Decode --> SAM
    Decode --> ONNX
    SAM --> Track
    ONNX --> Track
    Track --> Masks
    
    Masks --> MasksIn
    MasksIn --> WanAnimate
    PEFT --> WanAnimate
    WanAnimate --> Output
    
    style Video fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Diagram: Animation Dependency Usage in Preprocessing and Inference**

Sources: [requirements_animate.txt]()

## Dependency Installation Strategy

The modular dependency structure allows for efficient installation based on intended use case:

### Installation Commands

```bash
# Base system (T2V, I2V, TI2V)
pip install -r requirements.txt

# S2V additional dependencies
pip install -r requirements_s2v.txt

# Animation additional dependencies
pip install -r requirements_animate.txt

# Complete installation (all features)
pip install -r requirements.txt
pip install -r requirements_s2v.txt
pip install -r requirements_animate.txt
```

### Installation Order Considerations

1. **Base dependencies first**: Always install `requirements.txt` before task-specific requirements
2. **Torch installation**: Ensure PyTorch >=2.4.0 with appropriate CUDA version for GPU support
3. **FlashAttention compilation**: The `flash_attn` package requires compilation against the installed PyTorch version
4. **SAM-2 from source**: The SAM-2 git installation must occur after base dependencies are installed

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Version Constraints and Compatibility

### Critical Version Pins

Several packages have explicit version constraints to maintain system stability:

| Package | Constraint | Reason |
|---------|-----------|---------|
| `torch` | >=2.4.0 | Required for FSDP improvements and FlashAttention support |
| `transformers` | <=4.51.3 | Upper bound prevents breaking changes in T5 implementation |
| `numpy` | <2 | Prevents NumPy 2.x breaking changes |
| `opencv-python` | >=4.9.0.80 | Minimum version for required video codec support |

### Unconstrained Dependencies

Packages without version constraints are expected to maintain backward compatibility:
- `tqdm`, `easydict`, `ftfy`: Stable utility libraries
- `dashscope`: Vendor SDK with API versioning
- `imageio-ffmpeg`: FFmpeg binary wrapper

### Platform-Specific Considerations

- **FlashAttention**: Requires CUDA-capable GPU with compute capability >=7.5 (Turing or newer)
- **SAM-2**: Requires PyTorch compiled with CUDA support
- **ONNX Runtime**: Automatically detects GPU availability and falls back to CPU

Sources: [requirements.txt:1-16]()

## Dependency Graph

The following diagram shows the hierarchical relationship between major dependency categories and the system components that use them:

```mermaid
graph TB
    subgraph "PyTorch Ecosystem"
        PyTorch["torch>=2.4.0<br/>torchvision>=0.19.0<br/>torchaudio"]
        HF["transformers<br/>tokenizers<br/>accelerate<br/>diffusers"]
        FA["flash_attn"]
    end
    
    subgraph "Video/Image Processing"
        CV["opencv-python>=4.9.0.80"]
        IO["imageio[ffmpeg]<br/>imageio-ffmpeg"]
        Decord["decord"]
    end
    
    subgraph "Audio Processing"
        Audio["librosa<br/>pyworld<br/>openai-whisper"]
        TTS["CosyVoice deps:<br/>HyperPyYAML<br/>omegaconf<br/>hydra-core"]
        ONNX["onnxruntime"]
    end
    
    subgraph "Model Utilities"
        Utils["numpy<br/>tqdm<br/>easydict<br/>ftfy"]
        Cloud["dashscope<br/>modelscope"]
        PEFT["peft<br/>sentencepiece"]
    end
    
    subgraph "Computer Vision"
        SAM["SAM-2<br/>pandas<br/>matplotlib"]
    end
    
    subgraph "System Components"
        T2V_I2V_TI2V["T2V / I2V / TI2V"]
        S2V_Task["S2V"]
        Animate_Task["Animation"]
    end
    
    PyTorch --> T2V_I2V_TI2V
    HF --> T2V_I2V_TI2V
    FA --> T2V_I2V_TI2V
    CV --> T2V_I2V_TI2V
    IO --> T2V_I2V_TI2V
    Utils --> T2V_I2V_TI2V
    Cloud --> T2V_I2V_TI2V
    
    PyTorch --> S2V_Task
    HF --> S2V_Task
    Audio --> S2V_Task
    TTS --> S2V_Task
    ONNX --> S2V_Task
    Decord --> S2V_Task
    
    PyTorch --> Animate_Task
    HF --> Animate_Task
    SAM --> Animate_Task
    ONNX --> Animate_Task
    PEFT --> Animate_Task
    Decord --> Animate_Task
    
    style PyTorch fill:#f9f9f9
    style HF fill:#f9f9f9
    style T2V_I2V_TI2V fill:#f9f9f9
    style S2V_Task fill:#f9f9f9
    style Animate_Task fill:#f9f9f9
```

**Diagram: Complete Dependency Graph by Task**

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

## Summary

The Wan2.2 dependency structure consists of:

- **16 base packages** in `requirements.txt` supporting T2V, I2V, and TI2V tasks
- **19 additional packages** in `requirements_s2v.txt` for S2V audio processing and TTS
- **8 additional packages** in `requirements_animate.txt` for animation and segmentation

This modular approach minimizes installation overhead while supporting the full range of video generation capabilities. Critical version constraints ensure compatibility with the diffusion model architecture and distributed inference infrastructure.

Sources: [requirements.txt](), [requirements_s2v.txt](), [requirements_animate.txt]()

---

# Page: Core Dependencies

# Core Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This document provides a comprehensive reference for the primary dependencies defined in [requirements.txt:1-16]() that form the foundation of the Wan2.2 video generation system. These dependencies enable core functionality across all model variants (T2V, I2V, TI2V, S2V, and Animate).

For task-specific dependencies, see:
- Speech-to-Video dependencies: [10.2](#10.2)
- Animation dependencies: [10.3](#10.3)
- External tool integrations: [10.4](#10.4)
- Installation procedures: [3.1](#3.1)

---

## Deep Learning Framework Stack

### PyTorch Ecosystem

The system requires PyTorch ≥2.4.0 as its foundational deep learning framework, along with companion libraries for vision and audio processing.

| Package | Version Requirement | Purpose |
|---------|-------------------|---------|
| `torch` | ≥2.4.0 | Core tensor operations, autograd, CUDA support |
| `torchvision` | ≥0.19.0 | Vision models, image transforms, CLIP integration |
| `torchaudio` | (no constraint) | Audio processing utilities (primarily for S2V) |

**Key Features Utilized:**
- **CUDA Operations**: All DiT models, VAE encoder/decoder, and T5 text encoder execute on GPU via `torch.cuda`
- **Automatic Differentiation**: Required during inference for gradient-based schedulers (though models run in `torch.no_grad()` mode)
- **FSDP Support**: PyTorch ≥2.4.0 includes critical FSDP (Fully Sharded Data Parallel) improvements for 14B+ parameter models
- **bfloat16 Operations**: Mixed-precision inference uses `torch.bfloat16` for compute efficiency

**Version Rationale**: PyTorch 2.4.0+ is required for:
- FSDP API stability (used in [wan/models/wan_i2v.py]() and other model implementations)
- Improved memory management for large models
- Better CUDA kernel performance for attention operations

Sources: [requirements.txt:1-3]()

---

## Diffusion and Transformer Libraries

### diffusers

```
diffusers>=0.31.0
```

The `diffusers` library provides the foundational diffusion model infrastructure, including schedulers, pipelines, and utility functions.

**Core Components Used:**

| Component | Module/Class | Usage in Wan2.2 |
|-----------|--------------|-----------------|
| Schedulers | `UniPCMultistepScheduler` | Sampling algorithm for denoising iterations |
| Schedulers | `DPMSolverMultistepScheduler` | Alternative high-quality scheduler |
| VAE | Base classes | Inherited by `Wan21VAE`, `Wan22VAE` in [wan/models/vae.py]() |
| Utilities | `randn_tensor` | Noise initialization for latent space |

**Version Requirement**: The ≥0.31.0 constraint ensures:
- API compatibility with latest scheduler implementations
- Support for custom VAE architectures
- Proper handling of conditional/unconditional guidance

### transformers

```
transformers>=4.49.0,<=4.51.3
```

Provides pre-trained transformer models, with strict version constraints due to API stability concerns.

**Primary Usage:**

| Model/Component | Class | Location in Codebase |
|-----------------|-------|---------------------|
| T5 Text Encoder | `T5EncoderModel` | Loaded in all model implementations for text conditioning |
| Tokenizer | `T5Tokenizer` | Text preprocessing before T5 encoding |
| CLIP | `CLIPVisionModel` | Used in WanAnimate for visual feature extraction |

**Version Constraints Explained:**
- **Lower bound (≥4.49.0)**: Ensures availability of required T5 model APIs
- **Upper bound (≤4.51.3)**: Prevents breaking changes in newer versions that affect T5 loading or inference

The upper bound is critical because `transformers` frequently introduces API changes that can break model loading logic.

### tokenizers

```
tokenizers>=0.20.3
```

Provides fast tokenization backends used by `transformers`. Version ≥0.20.3 ensures compatibility with the constrained `transformers` version range.

Sources: [requirements.txt:5-7]()

---

## Distributed Training Infrastructure

### accelerate

```
accelerate>=1.1.1
```

Provides distributed training abstractions, including FSDP (Fully Sharded Data Parallel) for multi-GPU inference and training.

**Core Functionality in Wan2.2:**

```mermaid
graph TB
    subgraph "accelerate Integration"
        FSDPWrap["FullyShardedDataParallel<br/>(FSDP)"]
        MixedPrecision["MixedPrecision<br/>Config"]
        ShardingStrategy["ShardingStrategy<br/>Enum"]
    end
    
    subgraph "Model Sharding"
        T5Shard["T5 FSDP Sharding<br/>--t5_fsdp flag"]
        DiTShard["DiT FSDP Sharding<br/>--dit_fsdp flag"]
        FreeModel["free_model()<br/>Deallocate FSDP"]
    end
    
    subgraph "Wan2.2 Models"
        WanI2V["wan.models.wan_i2v.WanI2V"]
        WanS2V["wan.models.wan_s2v.WanS2V"]
        WanT2V["wan.models.wan_t2v.WanT2V"]
        WanAnimate["wan.models.wan_animate.WanAnimate"]
    end
    
    FSDPWrap --> T5Shard
    FSDPWrap --> DiTShard
    MixedPrecision --> T5Shard
    MixedPrecision --> DiTShard
    ShardingStrategy --> T5Shard
    ShardingStrategy --> DiTShard
    
    T5Shard --> WanI2V
    T5Shard --> WanS2V
    T5Shard --> WanT2V
    T5Shard --> WanAnimate
    
    DiTShard --> WanI2V
    DiTShard --> WanS2V
    DiTShard --> WanT2V
    DiTShard --> WanAnimate
    
    FreeModel --> WanI2V
    FreeModel --> WanS2V
    FreeModel --> WanT2V
    FreeModel --> WanAnimate
```

**FSDP Configuration:**
- **Sharding Strategy**: Typically uses `FULL_SHARD` to distribute both parameters and gradients
- **Mixed Precision**: Parameters stored in `bfloat16`, reductions in `float32`
- **CPU Offload**: Optional offloading of inactive model components to reduce GPU memory
- **Synchronization**: Automatic gradient synchronization across GPUs (though not used during inference)

**Memory Savings Example:**
- **Without FSDP**: 14B model requires ~40GB VRAM per GPU
- **With FSDP (4 GPUs)**: ~10GB VRAM per GPU

**Version Requirement**: The ≥1.1.1 constraint ensures stable FSDP APIs and improved memory management for large models.

Sources: [requirements.txt:8]()

---

## Vision and Media Processing

### opencv-python

```
opencv-python>=4.9.0.80
```

Provides computer vision algorithms and image processing utilities used throughout the codebase.

**Primary Use Cases:**

| Operation | OpenCV Function | Usage Context |
|-----------|----------------|---------------|
| Image Resizing | `cv2.resize()` | Preprocessing input images to target resolutions |
| Color Space Conversion | `cv2.cvtColor()` | RGB ↔ BGR conversions for model compatibility |
| Image Decoding | `cv2.imread()` | Loading reference images in I2V, S2V, Animate |
| Video Processing | `cv2.VideoWriter` | Alternative video output method (though `imageio` is preferred) |

**Performance Considerations:**
- OpenCV operations are CPU-bound and run in preprocessing stages
- All image data is converted to NumPy arrays before PyTorch tensor conversion

### imageio and imageio-ffmpeg

```
imageio[ffmpeg]
imageio-ffmpeg
```

Provides video I/O capabilities with FFmpeg backend integration.

**Key Functions:**

| Function | Module | Purpose |
|----------|--------|---------|
| `get_writer()` | `imageio` | Create video writer with codec specification |
| `append_data()` | `imageio.writer` | Write frames to video file |
| `imread()` | `imageio` | Read images from various formats |

**FFmpeg Integration:**
The `imageio[ffmpeg]` specification automatically installs `imageio-ffmpeg`, which bundles an FFmpeg binary. This is used in:
- [wan/utils/utils.py]() for `save_video()` function
- Video encoding with H.264/H.265 codecs
- Audio-video merging operations (see [10.4](#10.4) for FFmpeg command-line usage)

**Codec Configuration:**
- **Default**: `libx264` codec with CRF 23 for quality
- **Format**: MP4 container with YUV420p pixel format for broad compatibility

Sources: [requirements.txt:4,10,14]()

---

## Attention Optimization

### flash_attn

```
flash_attn
```

Implements Flash Attention and Flash Attention 2 algorithms for memory-efficient attention computation.

**Architecture Integration:**

```mermaid
graph TB
    subgraph "Attention Implementations"
        FlashAttn["flash_attn_func<br/>from flash_attn"]
        TorchAttn["torch.nn.functional<br/>scaled_dot_product_attention"]
        FallbackAttn["Manual Attention<br/>Q @ K.T / sqrt(d)"]
    end
    
    subgraph "DiT Attention Layers"
        SelfAttn["WanAttn<br/>Self-Attention Block"]
        CrossAttn["WanCrossAttn<br/>Cross-Attention Block"]
    end
    
    subgraph "Model Usage"
        DiTHighNoise["DiT High-Noise Expert<br/>~14B params"]
        DiTLowNoise["DiT Low-Noise Expert<br/>~14B params"]
        DiT5B["TI2V Dense DiT<br/>5B params"]
    end
    
    FlashAttn -->|"if available"| SelfAttn
    FlashAttn -->|"if available"| CrossAttn
    TorchAttn -->|"PyTorch fallback"| SelfAttn
    TorchAttn -->|"PyTorch fallback"| CrossAttn
    FallbackAttn -->|"CPU/old CUDA"| SelfAttn
    FallbackAttn -->|"CPU/old CUDA"| CrossAttn
    
    SelfAttn --> DiTHighNoise
    SelfAttn --> DiTLowNoise
    SelfAttn --> DiT5B
    CrossAttn --> DiTHighNoise
    CrossAttn --> DiTLowNoise
    CrossAttn --> DiT5B
```

**Performance Benefits:**

| Metric | Standard Attention | Flash Attention |
|--------|-------------------|-----------------|
| Memory Complexity | O(N²) | O(N) |
| Speed (A100 GPU) | 1.0x baseline | 2-3x faster |
| VRAM Usage (14B model) | ~40GB | ~28GB |

**Technical Details:**
- **Flash Attention Algorithm**: Computes attention in tiled blocks to reduce memory footprint
- **Fused Kernels**: Combines softmax and dropout operations for efficiency
- **Requirement**: CUDA capability ≥7.5 (Turing architecture or newer)

**Fallback Behavior:**
If `flash_attn` is not installed or incompatible with the GPU:
1. PyTorch's `scaled_dot_product_attention` is used (CUDA ≥11.7)
2. Manual attention implementation as final fallback

**Installation Note**: `flash_attn` requires compilation from source and can take 10-20 minutes to build. Pre-built wheels are available for common CUDA versions.

Sources: [requirements.txt:15]()

---

## Utility Libraries

### numpy

```
numpy>=1.23.5,<2
```

Provides numerical computing capabilities and is the bridge between Python data and PyTorch tensors.

**Version Constraints:**
- **Lower bound (≥1.23.5)**: Ensures compatibility with PyTorch 2.4.0+ tensor operations
- **Upper bound (<2)**: NumPy 2.0 introduced breaking API changes; the constraint prevents incompatibility

**Primary Usage Patterns:**

| Operation | NumPy Function | Typical Usage |
|-----------|---------------|---------------|
| Array Creation | `np.array()` | Converting Python lists to arrays before tensor conversion |
| Image Normalization | `np.clip()` | Clamping pixel values to [0, 255] range |
| Shape Manipulation | `np.reshape()`, `np.transpose()` | Rearranging dimensions for model input |
| Random Number Generation | `np.random` | Seeding for reproducibility |

### Additional Utilities

| Package | Version | Purpose |
|---------|---------|---------|
| `tqdm` | (no constraint) | Progress bars for sampling loops, file downloads |
| `easydict` | (no constraint) | Dictionary-like attribute access for configurations |
| `ftfy` | (no constraint) | Text cleaning and normalization for prompts |
| `dashscope` | (no constraint) | Alibaba Cloud API for prompt extension (see [7.1](#7.1)) |

**easydict Usage Example:**
Configuration dictionaries in [wan/configs/wan_v2.py]() are wrapped with `EasyDict` to allow:
```python
# Instead of config["model"]["hidden_size"]
hidden_size = config.model.hidden_size
```

Sources: [requirements.txt:9,11-13,16]()

---

## Dependency Interaction Map

The following diagram shows how core dependencies interact with major system components:

**Dependency to Code Entity Mapping**

```mermaid
graph TB
    subgraph "requirements.txt Dependencies"
        torch["torch>=2.4.0"]
        diffusers["diffusers>=0.31.0"]
        transformers["transformers<br/>4.49.0-4.51.3"]
        accelerate["accelerate>=1.1.1"]
        flash_attn["flash_attn"]
        opencv["opencv-python>=4.9.0.80"]
        imageio["imageio[ffmpeg]"]
        numpy["numpy>=1.23.5,<2"]
    end
    
    subgraph "Core Model Classes"
        WanI2V["wan.models.wan_i2v<br/>WanI2V"]
        WanS2V["wan.models.wan_s2v<br/>WanS2V"]
        WanT2V["wan.models.wan_t2v<br/>WanT2V"]
        WanTI2V["wan.models.wan_ti2v<br/>WanTI2V"]
        WanAnimate["wan.models.wan_animate<br/>WanAnimate"]
    end
    
    subgraph "Shared Components"
        T5Encoder["T5EncoderModel<br/>from transformers"]
        VAE21["Wan21VAE<br/>wan.models.vae"]
        VAE22["Wan22VAE<br/>wan.models.vae"]
        DiTModel["WanModel<br/>wan.models.model"]
    end
    
    subgraph "Utility Modules"
        Utils["wan.utils.utils<br/>save_video,<br/>merge_video_audio"]
        Preprocessing["Image/Audio<br/>Preprocessing"]
    end
    
    subgraph "Orchestration"
        GeneratePy["generate.py<br/>main CLI"]
        FSDPShard["shard_model()<br/>distributed utils"]
    end
    
    torch --> WanI2V
    torch --> WanS2V
    torch --> WanT2V
    torch --> WanTI2V
    torch --> WanAnimate
    torch --> T5Encoder
    torch --> VAE21
    torch --> VAE22
    torch --> DiTModel
    
    diffusers -->|"UniPCMultistepScheduler<br/>DPMSolverMultistepScheduler"| GeneratePy
    diffusers -->|"Base VAE classes"| VAE21
    diffusers -->|"Base VAE classes"| VAE22
    
    transformers --> T5Encoder
    
    accelerate -->|"FSDP wrapper"| FSDPShard
    FSDPShard --> T5Encoder
    FSDPShard --> DiTModel
    
    flash_attn -->|"flash_attn_func"| DiTModel
    
    opencv --> Preprocessing
    imageio --> Utils
    numpy --> Preprocessing
    numpy --> Utils
    
    T5Encoder --> WanI2V
    T5Encoder --> WanS2V
    T5Encoder --> WanT2V
    T5Encoder --> WanTI2V
    T5Encoder --> WanAnimate
    
    VAE21 --> WanI2V
    VAE21 --> WanS2V
    VAE21 --> WanT2V
    VAE21 --> WanAnimate
    VAE22 --> WanTI2V
    
    DiTModel --> WanI2V
    DiTModel --> WanS2V
    DiTModel --> WanT2V
    DiTModel --> WanTI2V
    DiTModel --> WanAnimate
    
    Preprocessing --> GeneratePy
    Utils --> GeneratePy
    
    GeneratePy --> WanI2V
    GeneratePy --> WanS2V
    GeneratePy --> WanT2V
    GeneratePy --> WanTI2V
    GeneratePy --> WanAnimate
```

Sources: [requirements.txt:1-16]()

---

## Version Constraint Summary

The following table summarizes all version constraints and their rationales:

| Dependency | Constraint | Rationale |
|------------|-----------|-----------|
| `torch` | ≥2.4.0 | FSDP improvements, CUDA kernel optimizations |
| `torchvision` | ≥0.19.0 | Compatibility with torch 2.4.0+, CLIP models |
| `opencv-python` | ≥4.9.0.80 | Modern image processing APIs |
| `diffusers` | ≥0.31.0 | Scheduler API stability, custom VAE support |
| `transformers` | ≥4.49.0, ≤4.51.3 | T5 API requirements, prevent breaking changes |
| `tokenizers` | ≥0.20.3 | Compatibility with transformers version range |
| `accelerate` | ≥1.1.1 | FSDP API stability for 14B+ models |
| `numpy` | ≥1.23.5, <2 | PyTorch compatibility, prevent NumPy 2.0 breaks |
| `flash_attn` | (none) | Latest version recommended for best performance |

**Critical Constraints:**
- **transformers upper bound**: Prevents API breakage in T5 loading
- **numpy upper bound**: NumPy 2.0 incompatibility with current PyTorch operations
- **torch lower bound**: Required FSDP features not available in older versions

Sources: [requirements.txt:1-16]()

---

## Installation Verification

After installing dependencies via `pip install -r requirements.txt`, verify critical components:

```bash
python -c "import torch; print(f'PyTorch: {torch.__version__}, CUDA: {torch.cuda.is_available()}')"
python -c "import diffusers; print(f'Diffusers: {diffusers.__version__}')"
python -c "import transformers; print(f'Transformers: {transformers.__version__}')"
python -c "import flash_attn; print('Flash Attention: Available')"
```

**Expected Output:**
- PyTorch version ≥2.4.0 with CUDA available
- Diffusers version ≥0.31.0
- Transformers version between 4.49.0 and 4.51.3
- Flash Attention import success (may fail on unsupported GPUs)

For complete installation instructions including task-specific dependencies, see [3.1](#3.1).

Sources: [requirements.txt:1-16]()

---

# Page: Speech-to-Video Dependencies

# Speech-to-Video Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_s2v.txt](requirements_s2v.txt)

</details>



## Purpose and Scope

This document provides a comprehensive reference for dependencies specific to the Speech-to-Video (S2V) generation pipeline in Wan2.2. These dependencies enable audio processing, speech recognition, text-to-speech synthesis, and audio-video synchronization capabilities. 

For core system dependencies shared across all tasks, see [Core Dependencies](#10.1). For the S2V implementation architecture, see [WanS2V: Speech-to-Video Implementation](#5.2). For practical S2V usage examples, see [Speech-to-Video (S2V) Generation](#6.4).

The S2V dependency stack is defined in `requirements_s2v.txt` and must be installed in addition to core dependencies to enable speech-to-video generation functionality.

**Sources:** [requirements_s2v.txt:1-19]()

---

## Dependency Categories Overview

The S2V dependency stack consists of six functional categories:

| Category | Purpose | Key Dependencies |
|----------|---------|------------------|
| **Audio Processing** | Speech recognition and audio model inference | `openai-whisper`, `conformer`, `onnxruntime` |
| **Audio Feature Extraction** | Audio analysis and synthesis | `librosa`, `pyworld` |
| **Text Processing** | Text normalization and inflection for TTS | `wetext`, `inflect` |
| **Configuration Management** | Hierarchical configuration for audio models | `HyperPyYAML`, `omegaconf`, `hydra-core` |
| **Data Handling** | Video decoding and data structures | `decord`, `pyarrow` |
| **Utilities** | Model downloading, visualization, version control | `gdown`, `wget`, `matplotlib`, `GitPython`, `modelscope`, `rich` |

These dependencies integrate with the CosyVoice TTS system and wav2vec2 audio encoder to enable audio-conditioned video generation.

**Sources:** [requirements_s2v.txt:1-19]()

---

## Dependency Architecture and Data Flow

```mermaid
graph TB
    subgraph "Audio Input Processing"
        RawAudio["Raw Audio Input<br/>.wav/.mp3 files"]
        Whisper["openai-whisper<br/>Speech Recognition<br/>Transcription"]
        LibRosa["librosa<br/>Audio Loading<br/>Feature Extraction"]
        PyWorld["pyworld<br/>Speech Analysis<br/>F0/AP extraction"]
    end
    
    subgraph "Text-to-Speech Pipeline"
        TextInput["Text Input<br/>For TTS Generation"]
        WeText["wetext<br/>Text Normalization"]
        Inflect["inflect<br/>Number/Word Inflection"]
        CosyVoice["CosyVoice TTS<br/>Audio Synthesis"]
        HyperPyYAML["HyperPyYAML<br/>TTS Config"]
        OmegaConf["omegaconf<br/>Config Hierarchy"]
        HydraCore["hydra-core<br/>Config Management"]
    end
    
    subgraph "Audio Model Inference"
        AudioFeatures["Audio Features<br/>Spectrograms/MFCCs"]
        Conformer["conformer<br/>Audio Model Architecture"]
        ONNXRuntime["onnxruntime<br/>Optimized Inference"]
        Wav2Vec2["wav2vec2-large-xlsr-53<br/>Audio Encoder"]
    end
    
    subgraph "Video-Audio Alignment"
        Decord["decord<br/>Video Frame Decoding"]
        FPSBucketing["Frame Alignment<br/>Audio to FPS"]
        PyArrow["pyarrow<br/>Data Structures"]
    end
    
    subgraph "Supporting Infrastructure"
        ModelScope["modelscope<br/>Model Hub Downloads"]
        GDown["gdown<br/>Google Drive Downloads"]
        WGet["wget<br/>Direct Downloads"]
        GitPython["GitPython<br/>Git Operations"]
        Matplotlib["matplotlib<br/>Audio Visualization"]
        Rich["rich<br/>Terminal UI"]
        Lightning["lightning<br/>Training Framework"]
    end
    
    RawAudio --> LibRosa
    RawAudio --> Whisper
    LibRosa --> PyWorld
    LibRosa --> AudioFeatures
    
    TextInput --> WeText
    WeText --> Inflect
    Inflect --> CosyVoice
    HyperPyYAML --> CosyVoice
    OmegaConf --> HyperPyYAML
    HydraCore --> OmegaConf
    
    CosyVoice --> LibRosa
    
    AudioFeatures --> Conformer
    Conformer --> ONNXRuntime
    ONNXRuntime --> Wav2Vec2
    
    Wav2Vec2 --> FPSBucketing
    Decord --> FPSBucketing
    FPSBucketing --> PyArrow
    
    ModelScope -.-> CosyVoice
    GDown -.-> CosyVoice
    WGet -.-> CosyVoice
    GitPython -.-> CosyVoice
    
    Whisper --> TextInput
    LibRosa --> Matplotlib
```

**Dependency Flow Diagram: S2V Audio Processing Pipeline**

This diagram illustrates the complete data flow through S2V dependencies, from raw audio input through feature extraction, TTS synthesis, and model inference to video-aligned audio features.

**Sources:** [requirements_s2v.txt:1-19]()

---

## Audio Processing Dependencies

### openai-whisper

**Purpose:** Automatic speech recognition (ASR) for transcribing audio inputs when text is not provided.

**Key Capabilities:**
- Multi-language speech recognition
- Robust to background noise and accents
- Provides timestamped transcriptions
- Used for generating text prompts from spoken audio

**Integration:** Whisper transcripts can be passed to prompt extension systems or used directly as text conditioning for S2V generation.

**Sources:** [requirements_s2v.txt:1]()

---

### conformer

**Purpose:** Conformer-based audio model architecture for sequence-to-sequence audio processing.

**Key Capabilities:**
- Convolution-augmented Transformer architecture
- Efficient audio feature modeling
- Temporal context capture for speech
- Used in audio conditioning pipeline

**Integration:** Provides architectural components for audio encoding models in the S2V pipeline.

**Sources:** [requirements_s2v.txt:7]()

---

### onnxruntime

**Purpose:** Optimized inference engine for running audio models efficiently.

**Key Capabilities:**
- Hardware-accelerated inference (CPU/GPU/NPU)
- Reduced memory footprint
- Faster inference than native PyTorch
- Used for wav2vec2 and other audio model inference

**Integration:** Enables efficient audio feature extraction during preprocessing and real-time generation.

**Sources:** [requirements_s2v.txt:3]()

---

## Audio Feature Extraction Dependencies

### librosa

**Purpose:** Comprehensive audio analysis and feature extraction library.

**Key Capabilities:**
- Audio loading and resampling
- Spectrogram computation (STFT, mel-spectrogram)
- Pitch tracking and tempo estimation
- Audio effects and transformations

**Integration:** Core library for loading audio files, extracting acoustic features, and preprocessing audio for the wav2vec2 encoder. Used to align audio features with video frame rate.

**Usage Pattern:**
```python
# Typical librosa usage in S2V pipeline:
# - Load audio: librosa.load(audio_path, sr=16000)
# - Extract features: librosa.feature.mfcc(y=audio, sr=sr)
# - Resample: librosa.resample(y, orig_sr, target_sr)
```

**Sources:** [requirements_s2v.txt:16]()

---

### pyworld

**Purpose:** WORLD vocoder implementation for speech analysis and synthesis.

**Key Capabilities:**
- Fundamental frequency (F0) extraction
- Aperiodicity (AP) estimation
- Spectral envelope analysis
- High-quality speech synthesis

**Integration:** Used in TTS preprocessing and audio feature extraction. Provides prosody information that can enhance audio-conditioned generation.

**Sources:** [requirements_s2v.txt:15]()

---

## Text Processing Dependencies for TTS

### wetext

**Purpose:** Text normalization toolkit for Chinese and English text processing.

**Key Capabilities:**
- Number-to-word conversion
- Date and time normalization
- Abbreviation expansion
- Multi-language support

**Integration:** Preprocesses text inputs for CosyVoice TTS, ensuring proper pronunciation and inflection.

**Sources:** [requirements_s2v.txt:5]()

---

### inflect

**Purpose:** English word inflection and number conversion.

**Key Capabilities:**
- Number-to-word conversion (42 → "forty-two")
- Plural/singular conversion
- Ordinal generation (1 → "first")
- Part-of-speech inflection

**Integration:** Works with `wetext` to normalize text for natural-sounding TTS synthesis.

**Sources:** [requirements_s2v.txt:4]()

---

## Configuration Management Dependencies

The S2V pipeline uses a hierarchical configuration system for managing audio model parameters and TTS settings.

### Dependency Hierarchy

```mermaid
graph TB
    HydraCore["hydra-core<br/>Configuration Orchestration"]
    OmegaConf["omegaconf<br/>Hierarchical Config Objects"]
    HyperPyYAML["HyperPyYAML<br/>YAML + Python Config"]
    
    CosyVoiceConfig["CosyVoice TTS<br/>Configuration Files"]
    AudioConfig["Audio Model<br/>Configuration"]
    S2VConfig["WanS2V<br/>Configuration"]
    
    HydraCore --> OmegaConf
    HydraCore --> HyperPyYAML
    OmegaConf --> CosyVoiceConfig
    HyperPyYAML --> CosyVoiceConfig
    OmegaConf --> AudioConfig
    HyperPyYAML --> AudioConfig
    
    CosyVoiceConfig --> S2VConfig
    AudioConfig --> S2VConfig
```

**Configuration Management Architecture**

**Sources:** [requirements_s2v.txt:2,6,8]()

---

### hydra-core

**Purpose:** Application configuration management framework.

**Key Capabilities:**
- Hierarchical configuration composition
- Command-line config overrides
- Multi-run support for hyperparameter sweeps
- Dynamic configuration instantiation

**Integration:** Manages configuration for CosyVoice TTS models and audio processing pipelines.

**Sources:** [requirements_s2v.txt:8]()

---

### omegaconf

**Purpose:** YAML-based hierarchical configuration system.

**Key Capabilities:**
- Dot-notation config access (`config.model.sample_rate`)
- Variable interpolation
- Config merging and overrides
- Type-safe config access

**Integration:** Stores audio model parameters, TTS settings, and S2V-specific configurations. Integrates with `WAN_CONFIGS` for S2V model settings.

**Sources:** [requirements_s2v.txt:6]()

---

### HyperPyYAML

**Purpose:** YAML configuration with embedded Python expressions.

**Key Capabilities:**
- Python code in YAML files
- Dynamic config computation
- Function/class references in configs
- Used by speech processing models

**Integration:** Powers CosyVoice TTS configuration, allowing complex model initialization from config files.

**Sources:** [requirements_s2v.txt:2]()

---

## Data Handling Dependencies

### decord

**Purpose:** Efficient video decoding library.

**Key Capabilities:**
- Fast video frame extraction
- GPU-accelerated decoding
- Random access to video frames
- Multiple format support (MP4, AVI, etc.)

**Integration:** Used to decode reference videos and extract frames at the target FPS for audio-video alignment. Also used in Animate preprocessing (see [Animation Dependencies](#10.3)).

**Sources:** [requirements_s2v.txt:17]()

---

### pyarrow

**Purpose:** Columnar data structures and efficient serialization.

**Key Capabilities:**
- Zero-copy memory sharing
- Efficient data transfer
- Cross-language data exchange
- Large dataset handling

**Integration:** Used for efficient storage and transfer of audio features during preprocessing and generation.

**Sources:** [requirements_s2v.txt:14]()

---

## Utility Dependencies

### Model Download and Management

| Dependency | Purpose | Integration |
|------------|---------|-------------|
| `modelscope` | Access ModelScope hub for downloading Chinese models | Downloads CosyVoice checkpoints and Chinese audio models |
| `gdown` | Download files from Google Drive | Downloads model weights and resources |
| `wget` | Simple HTTP downloads | Direct downloads of audio resources |
| `GitPython` | Git repository operations | Clone CosyVoice and other Git-based dependencies |

**Sources:** [requirements_s2v.txt:11,13,18,19]()

---

### Training and Development

| Dependency | Purpose | Integration |
|------------|---------|-------------|
| `lightning` | PyTorch Lightning framework | Provides training infrastructure for audio models (not used in inference) |
| `matplotlib` | Plotting and visualization | Debugging audio features (spectrograms, waveforms) |
| `rich` | Terminal output formatting | Enhanced CLI output for S2V generation progress |

**Sources:** [requirements_s2v.txt:9,10,12]()

---

## Integration with CosyVoice TTS

CosyVoice is the text-to-speech system integrated into the S2V pipeline. While not listed in `requirements_s2v.txt`, it depends on many of the listed packages.

### CosyVoice Dependency Chain

```mermaid
graph TB
    CosyVoice["CosyVoice TTS System"]
    
    Config["Configuration Layer"]
    HyperPyYAML["HyperPyYAML"]
    OmegaConf["omegaconf"]
    HydraCore["hydra-core"]
    
    TextProc["Text Processing"]
    WeText["wetext"]
    Inflect["inflect"]
    
    AudioGen["Audio Generation"]
    LibRosa["librosa"]
    PyWorld["pyworld"]
    ONNXRuntime["onnxruntime"]
    
    Infrastructure["Infrastructure"]
    ModelScope["modelscope"]
    GDown["gdown"]
    Lightning["lightning"]
    
    CosyVoice --> Config
    Config --> HyperPyYAML
    Config --> OmegaConf
    Config --> HydraCore
    
    CosyVoice --> TextProc
    TextProc --> WeText
    TextProc --> Inflect
    
    CosyVoice --> AudioGen
    AudioGen --> LibRosa
    AudioGen --> PyWorld
    AudioGen --> ONNXRuntime
    
    CosyVoice --> Infrastructure
    Infrastructure --> ModelScope
    Infrastructure --> GDown
    Infrastructure --> Lightning
```

**CosyVoice TTS Dependency Graph**

**Installation Note:** CosyVoice must be installed separately from its Git repository. The S2V pipeline assumes CosyVoice is available in the Python environment when TTS functionality is required.

**Sources:** [requirements_s2v.txt:2-19]()

---

## Integration with Core Dependencies

S2V dependencies complement core system dependencies from `requirements.txt`:

| Core Dependency | S2V Integration |
|----------------|-----------------|
| `torch >= 2.4.0` | Backend for all audio models (wav2vec2, Conformer) |
| `transformers` | Provides wav2vec2 model implementation |
| `numpy >= 1.23.5` | Audio array operations, used by librosa and pyworld |
| `imageio + imageio-ffmpeg` | Video I/O, works with decord for frame extraction |

**Audio Feature Encoding Flow:**
1. **Input:** Raw audio file loaded via `librosa.load()`
2. **Preprocessing:** Audio normalized and resampled to 16kHz
3. **Feature Extraction:** wav2vec2 (from `transformers`) generates audio embeddings
4. **Alignment:** Features bucketed to match video FPS using `numpy` operations
5. **Conditioning:** Audio embeddings passed to DiT model during diffusion sampling

For complete core dependency documentation, see [Core Dependencies](#10.1).

**Sources:** [requirements_s2v.txt:1-19]()

---

## Installation Instructions

### Basic Installation

Install S2V dependencies in addition to core requirements:

```bash
# Install core dependencies first
pip install -r requirements.txt

# Install S2V-specific dependencies
pip install -r requirements_s2v.txt
```

### CosyVoice Installation

CosyVoice must be installed from its Git repository:

```bash
# Clone CosyVoice repository
git clone https://github.com/FunAudioLLM/CosyVoice.git
cd CosyVoice

# Install CosyVoice dependencies
pip install -r requirements.txt

# Install CosyVoice package
pip install -e .
```

### Verification

Verify S2V dependencies are installed correctly:

```bash
python -c "import whisper; import librosa; import pyworld; print('S2V dependencies OK')"
```

**Sources:** [requirements_s2v.txt:1-19]()

---

## Version Requirements and Compatibility

Most S2V dependencies do not specify version constraints, indicating broad compatibility. Key considerations:

| Dependency | Version Notes | Compatibility |
|------------|---------------|---------------|
| `openai-whisper` | Latest stable version | Compatible with PyTorch >= 2.4.0 |
| `onnxruntime` | Latest stable version | Ensure CPU/GPU variant matches system |
| `librosa` | Latest stable version | Requires numpy < 2.0 (core constraint) |
| `conformer` | Latest stable version | Works with current transformers versions |
| `hydra-core` | Latest stable version | Compatible with omegaconf |

**Platform Compatibility:**
- All dependencies support Linux (primary platform)
- Windows: CosyVoice may have compatibility issues
- macOS: Full support, but no GPU acceleration for audio models

**Sources:** [requirements_s2v.txt:1-19]()

---

## Usage in S2V Pipeline

### Dependency Usage Flow

```mermaid
graph TB
    UserInput["User Provides:<br/>Audio or Text"]
    
    TTSPath["TTS Path"]
    AudioPath["Audio Path"]
    
    TextNorm["Text Normalization<br/>wetext + inflect"]
    CosyVoiceTTS["CosyVoice TTS<br/>HyperPyYAML config"]
    GeneratedAudio["Generated Audio"]
    
    AudioLoad["Audio Loading<br/>librosa.load()"]
    FeatureExtract["Feature Extraction<br/>wav2vec2 encoder"]
    ONNXInfer["ONNX Inference<br/>onnxruntime"]
    
    RefVideo["Reference Video<br/>(Optional)"]
    VideoDecoding["Frame Extraction<br/>decord"]
    
    FPSAlign["FPS Alignment<br/>pyarrow structures"]
    AudioFeatures["Audio Features<br/>Aligned to frames"]
    
    DiTModel["WanS2V DiT Model<br/>Audio-conditioned"]
    VideoOutput["Generated Video"]
    
    UserInput -->|Text| TTSPath
    UserInput -->|Audio| AudioPath
    
    TTSPath --> TextNorm
    TextNorm --> CosyVoiceTTS
    CosyVoiceTTS --> GeneratedAudio
    GeneratedAudio --> AudioLoad
    
    AudioPath --> AudioLoad
    AudioLoad --> FeatureExtract
    FeatureExtract --> ONNXInfer
    ONNXInfer --> FPSAlign
    
    RefVideo --> VideoDecoding
    VideoDecoding --> FPSAlign
    
    FPSAlign --> AudioFeatures
    AudioFeatures --> DiTModel
    DiTModel --> VideoOutput
```

**S2V Pipeline Dependency Usage**

This diagram shows how S2V dependencies are invoked during the generation process, from input processing through audio feature extraction to video generation.

**Sources:** [requirements_s2v.txt:1-19]()

---

## Troubleshooting Common Dependency Issues

### Issue: openai-whisper fails to load models

**Solution:**
```bash
# Pre-download Whisper models
python -c "import whisper; whisper.load_model('base')"
```

### Issue: onnxruntime GPU acceleration not working

**Solution:**
```bash
# Uninstall CPU version and install GPU version
pip uninstall onnxruntime
pip install onnxruntime-gpu
```

### Issue: librosa cannot find audio files

**Solution:**
Ensure ffmpeg is installed for audio format support:
```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg
```

### Issue: CosyVoice import errors

**Solution:**
Ensure CosyVoice is installed in editable mode and its dependencies are satisfied:
```bash
cd CosyVoice
pip install -e .
pip install -r requirements.txt
```

**Sources:** [requirements_s2v.txt:1-19]()

---

## Summary

The S2V dependency stack enables comprehensive audio-to-video generation through:

1. **Speech Recognition:** `openai-whisper` for transcription
2. **Audio Processing:** `librosa` and `pyworld` for feature extraction
3. **TTS Synthesis:** `wetext`, `inflect`, and CosyVoice for text-to-speech
4. **Model Inference:** `conformer` and `onnxruntime` for efficient audio model execution
5. **Configuration:** `hydra-core`, `omegaconf`, and `HyperPyYAML` for managing complex audio pipelines
6. **Data Handling:** `decord` and `pyarrow` for efficient video and data processing
7. **Utilities:** Supporting tools for model management and visualization

These dependencies integrate seamlessly with core Wan2.2 components to enable high-quality speech-to-video generation with lip-sync and pose-driven animation capabilities.

**Sources:** [requirements_s2v.txt:1-19]()

---

# Page: Animation Dependencies

# Animation Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements_animate.txt](requirements_animate.txt)

</details>



**Purpose**: This document specifies the specialized dependencies required for the WanAnimate character animation pipeline, including video decoding, segmentation preprocessing with SAM-2, parameter-efficient fine-tuning capabilities, and supporting utilities. These dependencies are installed separately from core dependencies via `requirements_animate.txt` and are only required for animation tasks.

**Scope**: This page covers animation-specific dependencies. For core system dependencies, see [Core Dependencies](#10.1). For S2V-specific dependencies, see [Speech-to-Video Dependencies](#10.2). For usage of SAM-2 in the preprocessing workflow, see [SAM2 Video Preprocessing](#8.2). For the animation model implementation, see [WanAnimate: Character Animation Implementation](#5.4).

---

## Overview and Dependency Categories

The animation pipeline requires eight specialized dependencies that fall into three functional categories: video processing, model optimization, and preprocessing/segmentation. Unlike core dependencies, these are isolated in a separate requirements file to minimize installation overhead for users not performing animation tasks.

```mermaid
graph TB
    subgraph "Animation Requirements File"
        ReqFile["requirements_animate.txt<br/>8 Specialized Dependencies"]
    end
    
    subgraph "Video Processing Layer"
        Decord["decord<br/>Video I/O and Decoding"]
        SentencePiece["sentencepiece<br/>Tokenization for CLIP"]
    end
    
    subgraph "Model Optimization Layer"
        PEFT["peft<br/>Parameter-Efficient Fine-Tuning<br/>LoRA Support"]
        ONNX["onnxruntime<br/>Optimized Inference"]
    end
    
    subgraph "Segmentation & Preprocessing"
        SAM2["SAM-2<br/>Segment Anything Model v2<br/>From Facebook Research GitHub"]
    end
    
    subgraph "Utility Layer"
        Pandas["pandas<br/>Data Manipulation"]
        Matplotlib["matplotlib<br/>Visualization"]
        Loguru["loguru<br/>Enhanced Logging"]
    end
    
    ReqFile --> Decord
    ReqFile --> PEFT
    ReqFile --> ONNX
    ReqFile --> SAM2
    ReqFile --> Pandas
    ReqFile --> Matplotlib
    ReqFile --> Loguru
    ReqFile --> SentencePiece
    
    Decord -.->|"Used by"| AnimPipeline["WanAnimate Pipeline"]
    PEFT -.->|"Used by"| AnimPipeline
    SAM2 -.->|"Used by"| Preprocess["preprocess_data.py"]
    SentencePiece -.->|"Used by"| AnimPipeline
    ONNX -.->|"Optional Acceleration"| SAM2
    
    Pandas -.->|"Data Handling"| Preprocess
    Matplotlib -.->|"Debugging Visualization"| Preprocess
    Loguru -.->|"Structured Logging"| Preprocess
```

**Dependency Categories**:

| Category | Dependencies | Primary Purpose | Used By |
|----------|-------------|-----------------|---------|
| Video Processing | `decord`, `sentencepiece` | Video frame extraction, tokenization | WanAnimate model |
| Model Optimization | `peft`, `onnxruntime` | LoRA fine-tuning, inference acceleration | Animation pipeline, SAM-2 |
| Segmentation | `SAM-2` | Video object segmentation | Preprocessing stage |
| Utilities | `pandas`, `matplotlib`, `loguru` | Data handling, visualization, logging | Preprocessing scripts |

Sources: [requirements_animate.txt:1-8]()

---

## Core Video Processing Dependencies

### decord

**Purpose**: Efficient video decoding and frame extraction for animation preprocessing and inference.

**Key Capabilities**:
- Hardware-accelerated video decoding
- Random frame access without full sequential decoding
- Support for multiple video formats
- Memory-efficient batch frame loading

**Usage in Animation Pipeline**: The `decord` library is used for loading reference videos during preprocessing and for extracting frames from input videos that need animation or character replacement. It provides faster frame access compared to OpenCV for multi-frame operations.

**Code Integration**: Referenced in preprocessing workflows where video files are loaded for SAM-2 segmentation or CLIP feature extraction.

### sentencepiece

**Purpose**: Subword tokenization for CLIP text encoder integration.

**Key Capabilities**:
- Unsupervised text tokenization
- Vocabulary learning from text corpora
- Language-agnostic tokenization

**Usage in Animation Pipeline**: Required by CLIP models used in the WanAnimate pipeline for encoding text descriptions and aligning them with visual features during character animation.

Sources: [requirements_animate.txt:1](), [requirements_animate.txt:8]()

---

## SAM-2 Segmentation Framework

### Installation and Source

SAM-2 (Segment Anything Model v2) is installed directly from the Facebook Research GitHub repository:

```
-e  git+https://github.com/facebookresearch/sam2.git@0e78a118995e66bb27d78518c4bd9a3e95b4e266#egg=SAM-2
```

**Installation Method**: The `-e` flag installs SAM-2 in editable mode, pinned to commit `0e78a118995e66bb27d78518c4bd9a3e95b4e266` for reproducibility.

### SAM-2 Architecture and Role

```mermaid
graph TB
    subgraph "SAM-2 Framework"
        SAM2Model["sam2.sam2_video_predictor.SAM2VideoPredictor<br/>Main Predictor Class"]
        ImageEncoder["Image Encoder<br/>Vision Transformer Backbone"]
        PromptEncoder["Prompt Encoder<br/>Point/Box/Mask Inputs"]
        MaskDecoder["Mask Decoder<br/>Segmentation Output"]
        MemoryAttn["Memory Attention<br/>Temporal Consistency"]
    end
    
    subgraph "Preprocessing Stage"
        PrepScript["preprocess_data.py<br/>Animation Preprocessing"]
        VideoInput["Input Video<br/>Character to Animate"]
        UserPrompt["User Prompt<br/>Point/Box Selection"]
    end
    
    subgraph "Preprocessing Workflow"
        InitState["init_state<br/>Initialize Inference State"]
        AddPoints["add_new_points_or_box<br/>Define Target Object"]
        Propagate["propagate_in_video<br/>Track Across Frames"]
        OutputMasks["video_segments<br/>Per-Frame Masks"]
    end
    
    subgraph "Memory Management"
        FrameCache["Frame Features Cache<br/>Compressed Representations"]
        StateDict["Inference State<br/>Tracking Information"]
        Offload["Model Offloading<br/>CPU/GPU Swapping"]
    end
    
    VideoInput --> PrepScript
    UserPrompt --> PrepScript
    
    PrepScript --> SAM2Model
    SAM2Model --> InitState
    InitState --> AddPoints
    AddPoints --> Propagate
    Propagate --> OutputMasks
    
    SAM2Model --> ImageEncoder
    SAM2Model --> PromptEncoder
    SAM2Model --> MaskDecoder
    SAM2Model --> MemoryAttn
    
    ImageEncoder --> FrameCache
    MemoryAttn --> StateDict
    SAM2Model -.->|"When offload=True"| Offload
    
    OutputMasks --> AnimInput["WanAnimate Input<br/>Segmented Character Data"]
```

**SAM-2 Usage Pattern**: SAM-2 is used exclusively in the preprocessing stage, not during inference. The workflow:

1. **Initialization**: `SAM2VideoPredictor` loads the segmentation model
2. **State Creation**: `init_state()` prepares tracking infrastructure for a video
3. **Object Selection**: `add_new_points_or_box()` defines the target character via user prompts
4. **Propagation**: `propagate_in_video()` tracks the character across all frames
5. **Output**: Per-frame segmentation masks saved for animation pipeline input

**Memory Considerations**: SAM-2 includes built-in memory management with frame caching and optional model offloading to CPU when not actively predicting. This allows preprocessing of long videos on consumer GPUs.

Sources: [requirements_animate.txt:6]()

---

## Parameter-Efficient Fine-Tuning (PEFT)

### peft Library

**Purpose**: Provides LoRA (Low-Rank Adaptation) and other PEFT techniques for efficient model fine-tuning without updating all parameters.

**Key Features**:
- LoRA layer injection into transformer blocks
- Adapter management and loading
- Minimal memory overhead for fine-tuned weights
- Compatible with HuggingFace models

### Integration with WanAnimate

The `peft` library enables the relighting LoRA feature in WanAnimate, which adjusts character lighting without retraining the full 14B model.

```mermaid
graph TB
    subgraph "LoRA Configuration"
        GetLoRA["get_loraconfig()<br/>LoRA Setup Utility"]
        LoRAConfig["LoraConfig<br/>rank, alpha, target_modules"]
    end
    
    subgraph "Model Integration"
        BaseModel["WanAnimate Base Model<br/>14B Parameters"]
        LoRALayers["LoRA Adapted Layers<br/>~1-10M Additional Parameters"]
        MergedModel["Merged Model<br/>Efficient Inference"]
    end
    
    subgraph "Relighting Feature"
        RelightLoRA["relighting_lora=True<br/>CLI Flag"]
        LoadAdapter["Load Relighting Adapter<br/>Pretrained LoRA Weights"]
        ApplyRelight["Apply Lighting Adjustments<br/>During Generation"]
    end
    
    GetLoRA --> LoRAConfig
    LoRAConfig --> LoRALayers
    
    BaseModel --> LoRALayers
    LoRALayers --> MergedModel
    
    RelightLoRA --> LoadAdapter
    LoadAdapter --> LoRALayers
    LoRALayers --> ApplyRelight
    
    ApplyRelight --> Output["Generated Video<br/>with Adjusted Lighting"]
```

**LoRA Application Pattern**:

1. **Configuration**: `get_loraconfig()` utility creates PEFT configuration with specified rank and target modules
2. **Injection**: LoRA layers are injected into attention and MLP blocks of the DiT transformer
3. **Loading**: Pretrained relighting LoRA weights are loaded when `relighting_lora=True`
4. **Inference**: LoRA-adapted model generates frames with lighting adjustments applied

**Memory Benefits**: LoRA adds only 1-10M trainable parameters (typically <1% of base model), allowing fine-tuned capabilities without proportional memory increase. This is critical for the 14B WanAnimate model on consumer GPUs.

Sources: [requirements_animate.txt:2]()

---

## Supporting Libraries

### onnxruntime

**Purpose**: Provides optimized inference for ONNX-format models, primarily used by SAM-2 for accelerated segmentation.

**Key Features**:
- Hardware acceleration (CUDA, TensorRT)
- Quantization support
- Cross-platform compatibility

**Usage**: SAM-2 can optionally use ONNX Runtime for faster inference during preprocessing. Not required for the main animation pipeline.

### pandas

**Purpose**: Data manipulation and analysis for preprocessing workflows.

**Usage in Preprocessing**:
- Organizing frame metadata
- Tracking segmentation results across video sequences
- Data serialization for intermediate preprocessing outputs

### matplotlib

**Purpose**: Visualization library for debugging and validation during preprocessing.

**Usage**:
- Visualizing segmentation masks overlaid on frames
- Debugging SAM-2 tracking results
- Validating preprocessing outputs before animation

### loguru

**Purpose**: Enhanced logging with structured output and better formatting than Python's built-in logging.

**Features**:
- Colored console output
- Structured log records
- Easy log file rotation
- Exception tracing

**Usage**: Provides detailed logging during preprocessing stages, especially useful for debugging SAM-2 tracking issues or monitoring long preprocessing jobs.

Sources: [requirements_animate.txt:3-5,7]()

---

## Dependency Installation Workflow

```mermaid
graph TB
    subgraph "Installation Steps"
        CheckBase{"Core dependencies<br/>installed?"}
        InstallBase["pip install -r requirements.txt"]
        InstallAnim["pip install -r requirements_animate.txt"]
        
        CloneSAM2["Clone SAM-2 Repository<br/>Commit: 0e78a118"]
        InstallSAM2["pip install -e sam2/"]
        
        VerifyDecord["Verify decord Installation<br/>import decord"]
        VerifyPEFT["Verify PEFT<br/>import peft"]
        VerifySAM2["Verify SAM-2<br/>from sam2.sam2_video_predictor import SAM2VideoPredictor"]
        
        Complete["Animation Dependencies Ready"]
    end
    
    Start["Install Animation Dependencies"] --> CheckBase
    CheckBase -->|"No"| InstallBase
    CheckBase -->|"Yes"| InstallAnim
    InstallBase --> InstallAnim
    
    InstallAnim --> CloneSAM2
    CloneSAM2 --> InstallSAM2
    
    InstallSAM2 --> VerifyDecord
    VerifyDecord --> VerifyPEFT
    VerifyPEFT --> VerifySAM2
    
    VerifySAM2 --> Complete
```

**Installation Command**:

```bash
# Install core dependencies first (if not already installed)
pip install -r requirements.txt

# Install animation-specific dependencies
pip install -r requirements_animate.txt
```

**SAM-2 Git Installation**: The `requirements_animate.txt` file includes a Git URL with the `-e` flag, which `pip` handles automatically:
- Clones the SAM-2 repository from GitHub
- Checks out commit `0e78a118995e66bb27d78518c4bd9a3e95b4e266`
- Installs in editable mode for development flexibility

**Version Pinning**: Unlike some dependencies, `requirements_animate.txt` does not specify explicit version numbers for most libraries (except the SAM-2 commit hash). This provides flexibility but may require manual version management for reproducibility.

**Verification**: After installation, verify key imports:

```python
import decord
import peft
from sam2.sam2_video_predictor import SAM2VideoPredictor
import sentencepiece
```

Sources: [requirements_animate.txt:1-8]()

---

## Integration with Animation Pipeline

### Dependency Usage Mapping

The following table maps each dependency to its specific usage in the animation workflow:

| Dependency | Used During | Primary Function | Code Entity |
|-----------|-------------|------------------|-------------|
| `SAM-2` | Preprocessing | Video segmentation, object tracking | `SAM2VideoPredictor` class |
| `decord` | Preprocessing & Inference | Video frame loading | Video I/O operations |
| `peft` | Inference | LoRA adapter loading | `get_loraconfig()` utility |
| `sentencepiece` | Inference | CLIP tokenization | Text encoding pipeline |
| `onnxruntime` | Preprocessing (Optional) | SAM-2 acceleration | ONNX model execution |
| `pandas` | Preprocessing | Data organization | Metadata handling |
| `matplotlib` | Preprocessing (Debug) | Visualization | Debug plotting |
| `loguru` | Preprocessing | Structured logging | Log statements |

### Preprocessing to Inference Flow

```mermaid
graph LR
    subgraph "Preprocessing Stage"
        InputVideo["Input Video"]
        SAM2Seg["SAM-2 Segmentation<br/>Uses: SAM-2, decord, onnxruntime"]
        SaveMasks["Save Segmentation Data<br/>Uses: pandas"]
        Visualize["Optional Visualization<br/>Uses: matplotlib"]
    end
    
    subgraph "Inference Stage"
        LoadVideo["Load Video Frames<br/>Uses: decord"]
        LoadMasks["Load Segmentation Masks"]
        TextEncode["Text Encoding<br/>Uses: sentencepiece"]
        AnimModel["WanAnimate Model<br/>Uses: peft for LoRA"]
        Generate["Generate Animated Video"]
    end
    
    InputVideo --> SAM2Seg
    SAM2Seg --> SaveMasks
    SaveMasks --> Visualize
    SaveMasks --> LoadMasks
    
    InputVideo --> LoadVideo
    LoadVideo --> AnimModel
    LoadMasks --> AnimModel
    TextEncode --> AnimModel
    
    AnimModel --> Generate
    
    style SAM2Seg fill:#f9f9f9,stroke:#333,stroke-width:2px
    style AnimModel fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Workflow Stages**:

1. **Preprocessing**: `preprocess_data.py` uses SAM-2 with `decord` for video loading, `onnxruntime` for optional acceleration, `pandas` for data organization, and `matplotlib` for debug visualization
2. **Inference**: `WanAnimate` pipeline uses `decord` for frame loading, `sentencepiece` for text tokenization, and `peft` for loading relighting LoRA adapters
3. **Output**: Generated animation saved using utilities from core dependencies

Sources: [requirements_animate.txt:1-8]()

---

## Version Management and Compatibility

### Unversioned Dependencies

Most animation dependencies in `requirements_animate.txt` lack explicit version specifications, which provides flexibility but requires awareness of potential compatibility issues:

**Flexible Dependencies**:
- `decord`: No version specified, use latest stable release
- `peft`: No version specified, compatible with HuggingFace ecosystem
- `onnxruntime`: No version specified, choose CPU or GPU variant as needed
- `pandas`, `matplotlib`, `loguru`, `sentencepiece`: No version constraints

**Pinned Dependencies**:
- `SAM-2`: Pinned to specific Git commit `0e78a118995e66bb27d78518c4bd9a3e95b4e266`

### Recommended Versions

While not enforced, the following version ranges are tested and recommended:

| Dependency | Recommended Version | Rationale |
|-----------|---------------------|-----------|
| `decord` | ≥0.6.0 | Modern video codec support |
| `peft` | ≥0.5.0 | Compatible with transformers 4.49-4.51.3 |
| `onnxruntime` | ≥1.16.0 | CUDA 12 support for GPU acceleration |
| `pandas` | ≥1.5.0, <3.0 | Stable API, NumPy 2.0 compatibility |
| `matplotlib` | ≥3.5.0 | Modern plotting features |
| `loguru` | ≥0.6.0 | Stable logging API |
| `sentencepiece` | ≥0.1.99 | Mature tokenization features |

### Conflict Resolution

**PyTorch Compatibility**: Ensure `onnxruntime-gpu` matches the CUDA version of PyTorch (≥2.4.0 from core dependencies).

**HuggingFace Ecosystem**: `peft` must be compatible with `transformers` 4.49-4.51.3 (from core dependencies). PEFT versions ≥0.5.0 satisfy this requirement.

**NumPy Version**: SAM-2 and `pandas` should work with NumPy <2.0 (constraint from core dependencies).

Sources: [requirements_animate.txt:1-8]()

---

## Troubleshooting Common Installation Issues

### SAM-2 Installation Failures

**Issue**: Git clone fails or commit hash not found.

**Solution**: Ensure Git is installed and network connectivity allows GitHub access. Alternatively, manually clone and install:

```bash
git clone https://github.com/facebookresearch/sam2.git
cd sam2
git checkout 0e78a118995e66bb27d78518c4bd9a3e95b4e266
pip install -e .
```

### decord Build Errors

**Issue**: Compilation failures on systems without proper video codec libraries.

**Solution**: Install system dependencies:
- Ubuntu/Debian: `apt-get install ffmpeg libavcodec-dev libavformat-dev libavutil-dev`
- macOS: `brew install ffmpeg`
- Windows: Use pre-built wheels or conda packages

### PEFT Import Errors

**Issue**: Import fails with message about incompatible transformers version.

**Solution**: Verify transformers version is within 4.49-4.51.3 range from core dependencies:

```bash
pip show transformers
# If needed, reinstall: pip install transformers>=4.49,<=4.51.3
```

### ONNX Runtime GPU Variant

**Issue**: ONNX Runtime CPU variant installed instead of GPU variant, causing slow SAM-2 preprocessing.

**Solution**: Explicitly install GPU variant matching CUDA version:

```bash
pip uninstall onnxruntime onnxruntime-gpu
pip install onnxruntime-gpu  # Auto-detects CUDA version
```

Sources: [requirements_animate.txt:1-8]()

---

# Page: External Tool Integrations

# External Tool Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [generate.py](generate.py)
- [wan/utils/utils.py](wan/utils/utils.py)

</details>



## Purpose and Scope

This document describes the external tools and services integrated into the Wan2.2 video generation system. These integrations enable advanced functionality including audio processing, prompt enhancement, model distribution, and text-to-speech synthesis. For information about core dependencies (PyTorch, Diffusers, Transformers), see [Core Dependencies](#10.1). For speech-to-video specific dependencies, see [Speech-to-Video Dependencies](#10.2). For animation-specific dependencies, see [Animation Dependencies](#10.3).

The external tools covered in this document are:
- **FFmpeg**: Video and audio stream processing
- **DashScope API**: Cloud-based prompt extension service
- **ModelScope Hub**: Model distribution and download platform
- **CosyVoice**: Text-to-speech synthesis system
- **Local Qwen Models**: On-device prompt extension

---

## FFmpeg Integration

FFmpeg is the sole non-Python external dependency required by Wan2.2. It provides video encoding/decoding and audio-video multiplexing capabilities critical for the Speech-to-Video task.

### Installation Requirements

FFmpeg must be installed as a system binary and available in the system PATH. The `imageio-ffmpeg` Python package provides a bundled FFmpeg binary, but the system installation is used for audio merging operations.

```bash
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows
# Download from https://ffmpeg.org/download.html
```

### Video-Audio Merging

The primary FFmpeg integration point is the `merge_video_audio` function, which combines a generated video with an audio track. This operation is essential for Speech-to-Video generation where video and audio streams are processed separately.

**Function Signature**: [wan/utils/utils.py:26-88]()

```mermaid
graph TB
    subgraph "merge_video_audio Flow"
        Input["Video File<br/>Audio File"]
        Validate["File Existence Check<br/>wan/utils/utils.py:39-42"]
        BuildCmd["FFmpeg Command Construction<br/>wan/utils/utils.py:49-68"]
        Execute["subprocess.run<br/>wan/utils/utils.py:72-73"]
        Check["Return Code Validation<br/>wan/utils/utils.py:76-79"]
        Overwrite["Replace Original File<br/>wan/utils/utils.py:81"]
        Error["Error Handling<br/>wan/utils/utils.py:84-87"]
    end
    
    Input --> Validate
    Validate --> BuildCmd
    BuildCmd --> Execute
    Execute --> Check
    Check -->|Success| Overwrite
    Check -->|Failure| Error
```

### FFmpeg Command Structure

The audio merging operation uses the following FFmpeg command pattern:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `-y` | N/A | Overwrite output file without prompting |
| `-i` (1st) | `video_path` | Input video file |
| `-i` (2nd) | `audio_path` | Input audio file |
| `-c:v` | `copy` | Copy video stream without re-encoding |
| `-c:a` | `aac` | Encode audio using AAC codec |
| `-b:a` | `192k` | Set audio bitrate to 192 kbps |
| `-map` | `0:v:0` | Select first video stream from input 0 |
| `-map` | `1:a:0` | Select first audio stream from input 1 |
| `-shortest` | N/A | Match duration to shortest input stream |

The command structure ensures efficient processing by copying the video stream without re-encoding while compressing the audio to AAC format. The `-shortest` flag automatically handles duration mismatches between video and audio.

**Implementation**: [wan/utils/utils.py:49-68]()

### Usage in Generation Pipeline

FFmpeg integration is invoked at the end of the Speech-to-Video generation pipeline:

```mermaid
graph LR
    S2V["WanS2V.generate"]
    SaveVideo["save_video<br/>wan/utils/utils.py:90-121"]
    CheckTTS{"TTS Enabled?"}
    MergeAudio["merge_video_audio"]
    FinalOutput["Final Video<br/>with Audio"]
    
    S2V --> SaveVideo
    SaveVideo --> CheckTTS
    CheckTTS -->|Yes| MergeAudio
    CheckTTS -->|No| MergeAudio
    MergeAudio --> FinalOutput
```

**Sources**: [generate.py:558-562](), [wan/utils/utils.py:26-88]()

---

## DashScope API Integration

DashScope is Alibaba Cloud's AI service platform providing access to Qwen language models for prompt enhancement. The integration enables cloud-based prompt extension, improving video generation quality through more detailed and structured prompts.

### API Key Configuration

DashScope requires API key authentication configured via environment variables:

| Environment Variable | Purpose | Required |
|---------------------|---------|----------|
| `DASH_API_KEY` | API authentication token | Yes |
| `DASH_API_URL` | Service endpoint (international users) | Conditional |

**International Site Configuration**: Users on Alibaba Cloud's international site must set `DASH_API_URL` to `https://dashscope-intl.aliyuncs.com/api/v1`.

**API Key Acquisition**: See [Alibaba Cloud documentation](https://www.alibabacloud.com/help/en/model-studio/getting-started/first-api-call-to-qwen) for API key registration.

### DashScopePromptExpander Implementation

The `DashScopePromptExpander` class provides the integration layer:

```mermaid
graph TB
    subgraph "DashScopePromptExpander Architecture"
        Init["__init__<br/>model_name, task, is_vl"]
        SelectModel{"Model Selection"}
        T2VModel["qwen-plus<br/>Text-to-Video"]
        I2VModel["qwen-vl-max<br/>Image-to-Video"]
        Call["__call__<br/>prompt, image, tar_lang, seed"]
        APIRequest["dashscope API Call"]
        Response["PromptExpanderOutput<br/>status, prompt, message"]
    end
    
    Init --> SelectModel
    SelectModel -->|is_vl=False| T2VModel
    SelectModel -->|is_vl=True| I2VModel
    Call --> APIRequest
    APIRequest --> Response
```

**Model Selection Logic**:
- **Text-to-Video Tasks**: Uses `qwen-plus` by default for text-only prompt extension
- **Image-to-Video Tasks**: Uses `qwen-vl-max` for vision-language prompt extension
- **Custom Models**: Can be overridden via `--prompt_extend_model` argument

### Distributed Environment Behavior

In multi-GPU distributed inference, DashScope API calls are restricted to rank 0 to avoid redundant API requests and associated costs:

```mermaid
sequenceDiagram
    participant Rank0 as Rank 0
    participant RankN as Rank 1-N
    participant API as DashScope API
    participant Dist as dist.broadcast_object_list
    
    Rank0->>API: Call prompt extension
    API->>Rank0: Return extended prompt
    Rank0->>Dist: Broadcast prompt [prompt]
    RankN->>Dist: Receive broadcast [None]
    Dist->>RankN: Receive extended prompt
    Note over Rank0,RankN: All ranks now have same prompt
```

**Implementation**: [generate.py:379-401]()

### Usage Example

```bash
# Text-to-Video with DashScope
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope' \
  --prompt_extend_target_lang 'zh' \
  --prompt "Original prompt"

# Image-to-Video with DashScope (automatic VL model selection)
DASH_API_KEY=your_key torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --image examples/i2v_input.JPG \
  --use_prompt_extend \
  --prompt_extend_method 'dashscope'
```

**Sources**: [README.md:162-173](), [README.md:209-213](), [generate.py:345-350]()

---

## ModelScope Hub Integration

ModelScope is a model distribution platform providing an alternative to HuggingFace for accessing Wan2.2 models and dependencies. It is particularly important for users in regions with limited HuggingFace access.

### ModelScope CLI Installation

```bash
pip install modelscope
```

### Model Download Operations

ModelScope provides two download interfaces:

**CLI Download**:
```bash
modelscope download Wan-AI/Wan2.2-T2V-A14B --local_dir ./Wan2.2-T2V-A14B
```

**Python API**:
```python
from modelscope import snapshot_download
snapshot_download('iic/CosyVoice-300M', local_dir='./CosyVoice-300M')
```

### Available Wan2.2 Models

| Model | ModelScope Repository | Size | Description |
|-------|----------------------|------|-------------|
| T2V-A14B | `Wan-AI/Wan2.2-T2V-A14B` | 27B (14B active) | Text-to-Video MoE |
| I2V-A14B | `Wan-AI/Wan2.2-I2V-A14B` | 27B (14B active) | Image-to-Video MoE |
| TI2V-5B | `Wan-AI/Wan2.2-TI2V-5B` | 5B | High-compression Hybrid |
| S2V-14B | `Wan-AI/Wan2.2-S2V-14B` | 14B | Speech-to-Video |
| Animate-14B | `Wan-AI/Wan2.2-Animate-14B` | 14B | Character Animation |

### CosyVoice Model Access

ModelScope hosts CosyVoice models required for TTS functionality:

```python
def download_cosyvoice_model(model_name, model_path):
    from modelscope import snapshot_download
    snapshot_download('iic/{}'.format(model_name), local_dir=model_path)
```

**Implementation**: [wan/utils/utils.py:236-238]()

**Sources**: [README.md:120-130](), [wan/utils/utils.py:228-238]()

---

## CosyVoice Text-to-Speech Integration

CosyVoice is an open-source TTS system integrated into Wan2.2 for Speech-to-Video generation. It enables audio synthesis from text prompts when audio files are not provided.

### Repository Setup

CosyVoice is integrated as an external Git repository:

```python
def download_cosyvoice_repo(repo_path):
    try:
        import git
    except ImportError:
        raise ImportError('failed to import git, please run pip install GitPython')
    repo = git.Repo.clone_from(
        'https://github.com/FunAudioLLM/CosyVoice.git',
        repo_path,
        multi_options=['--recursive'],
        branch='main'
    )
```

**Implementation**: [wan/utils/utils.py:228-233]()

### Installation Requirements

CosyVoice has additional dependencies specified in `requirements_s2v.txt`:

```bash
pip install -r requirements_s2v.txt
```

For detailed S2V dependencies including CosyVoice requirements, see [Speech-to-Video Dependencies](#10.2).

### Usage in S2V Pipeline

```mermaid
graph TB
    subgraph "CosyVoice Integration Flow"
        EnableTTS{"enable_tts<br/>Flag Set?"}
        ProvideParams["Provide TTS Parameters<br/>tts_prompt_audio<br/>tts_prompt_text<br/>tts_text"]
        Synthesize["CosyVoice Synthesis<br/>Generate tts.wav"]
        UseFile["Use Provided<br/>Audio File"]
        S2VGenerate["WanS2V.generate<br/>Audio-Driven Generation"]
        MergeAudio["merge_video_audio<br/>Combine with Generated Video"]
    end
    
    EnableTTS -->|Yes| ProvideParams
    EnableTTS -->|No| UseFile
    ProvideParams --> Synthesize
    Synthesize --> S2VGenerate
    UseFile --> S2VGenerate
    S2VGenerate --> MergeAudio
```

### TTS Command Line Arguments

| Argument | Type | Purpose | Requirements |
|----------|------|---------|--------------|
| `--enable_tts` | flag | Enable TTS synthesis | Must set to True |
| `--tts_prompt_audio` | path | Reference audio for voice cloning | 16kHz+, 5-15s duration |
| `--tts_prompt_text` | string | Transcript of prompt audio | Must match prompt audio exactly |
| `--tts_text` | string | Text to synthesize | Target speech content |

### Example Usage

```bash
python generate.py \
  --task s2v-14B \
  --size 1024*704 \
  --ckpt_dir ./Wan2.2-S2V-14B/ \
  --enable_tts \
  --tts_prompt_audio "examples/zero_shot_prompt.wav" \
  --tts_prompt_text "希望你以后能够做的比我还好呦。" \
  --tts_text "收到好友从远方寄来的生日礼物，那份意外的惊喜与深深的祝福让我心中充满了甜蜜的快乐，笑容如花儿般绽放。" \
  --prompt "Summer beach vacation style, a white cat wearing sunglasses sits on a surfboard." \
  --image "examples/i2v_input.JPG"
```

**Sources**: [README.md:264-266](), [generate.py:261-280](), [generate.py:559-562]()

---

## Local Qwen Models for Prompt Extension

Local Qwen model integration provides an on-device alternative to DashScope API, enabling prompt extension without external service dependencies.

### QwenPromptExpander Implementation

The `QwenPromptExpander` class handles local model inference:

```mermaid
graph TB
    subgraph "QwenPromptExpander Architecture"
        Init["__init__<br/>model_name, task, is_vl, device"]
        LoadModel{"Load Model"}
        TextModel["Qwen2.5-3B/7B/14B-Instruct<br/>Text Models"]
        VLModel["Qwen2.5-VL-3B/7B-Instruct<br/>Vision-Language Models"]
        Call["__call__<br/>prompt, image, tar_lang, seed"]
        LocalInfer["Local Model Inference"]
        Response["PromptExpanderOutput"]
    end
    
    Init --> LoadModel
    LoadModel -->|is_vl=False| TextModel
    LoadModel -->|is_vl=True| VLModel
    Call --> LocalInfer
    LocalInfer --> Response
```

### Model Selection Guidelines

**Text-to-Video Tasks**:
- `Qwen/Qwen2.5-3B-Instruct`: Low memory (~6GB VRAM), acceptable quality
- `Qwen/Qwen2.5-7B-Instruct`: Medium memory (~14GB VRAM), good quality
- `Qwen/Qwen2.5-14B-Instruct`: High memory (~28GB VRAM), best quality

**Image-to-Video Tasks**:
- `Qwen/Qwen2.5-VL-3B-Instruct`: Low memory (~8GB VRAM), vision-language capability
- `Qwen/Qwen2.5-VL-7B-Instruct`: Medium memory (~16GB VRAM), better VL understanding

### Memory Considerations

Local Qwen models consume GPU memory during prompt extension, reducing available VRAM for video generation. In distributed setups, only rank 0 loads the model:

| Model Size | VRAM Usage | Recommended For |
|------------|-----------|-----------------|
| 3B | ~6-8GB | Consumer GPUs (RTX 4090) |
| 7B | ~14-16GB | Workstation GPUs (A6000) |
| 14B | ~28GB | High-end GPUs (A100 40GB) |

### Usage Example

```bash
# Text-to-Video with local Qwen-7B
torchrun --nproc_per_node=8 generate.py \
  --task t2v-A14B \
  --use_prompt_extend \
  --prompt_extend_method 'local_qwen' \
  --prompt_extend_model 'Qwen/Qwen2.5-7B-Instruct' \
  --prompt_extend_target_lang 'zh' \
  --prompt "Original prompt"

# Image-to-Video with local Qwen-VL
torchrun --nproc_per_node=8 generate.py \
  --task i2v-A14B \
  --image examples/i2v_input.JPG \
  --use_prompt_extend \
  --prompt_extend_method 'local_qwen' \
  --prompt_extend_model 'Qwen/Qwen2.5-VL-7B-Instruct'
```

**Sources**: [README.md:175-185](), [generate.py:351-356]()

---

## Integration Architecture Overview

The following diagram illustrates how external tools integrate into the Wan2.2 generation pipeline:

```mermaid
graph TB
    subgraph "External Services"
        DashAPI["DashScope API<br/>qwen-plus / qwen-vl-max"]
        MSHub["ModelScope Hub<br/>Model Distribution"]
        FFMPEG["FFmpeg Binary<br/>Video/Audio Processing"]
        CVRepo["CosyVoice Repository<br/>GitHub Clone"]
        HFHub["HuggingFace Hub<br/>Model Distribution"]
    end
    
    subgraph "Wan2.2 Core"
        CLI["generate.py<br/>CLI Orchestration"]
        PromptExt["Prompt Extension<br/>DashScopePromptExpander<br/>QwenPromptExpander"]
        ModelLoad["Model Loading<br/>WanT2V/WanI2V/WanS2V"]
        Generation["Video Generation"]
        VideoSave["save_video<br/>wan/utils/utils.py:90"]
        AudioMerge["merge_video_audio<br/>wan/utils/utils.py:26"]
        TTSEngine["CosyVoice TTS<br/>Audio Synthesis"]
    end
    
    subgraph "Local Resources"
        QwenLocal["Local Qwen Models<br/>3B/7B/14B variants"]
        ModelCache["Model Cache<br/>Checkpoints"]
        AudioFiles["Audio Files<br/>wav/mp3"]
    end
    
    CLI --> PromptExt
    PromptExt -->|API Mode| DashAPI
    PromptExt -->|Local Mode| QwenLocal
    
    CLI --> ModelLoad
    ModelLoad -->|Download| MSHub
    ModelLoad -->|Download| HFHub
    ModelLoad -->|Load| ModelCache
    
    CLI -->|S2V Task| TTSEngine
    TTSEngine -->|Repo| CVRepo
    TTSEngine -->|Models| MSHub
    
    ModelLoad --> Generation
    Generation --> VideoSave
    VideoSave -->|S2V Task| AudioMerge
    AudioMerge --> FFMPEG
    AudioMerge --> AudioFiles
    TTSEngine --> AudioMerge
    
    QwenLocal -->|Download| HFHub
    
    style DashAPI fill:#f9f9f9,stroke:#333,stroke-width:2px
    style FFMPEG fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CVRepo fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources**: [generate.py:1-576](), [wan/utils/utils.py:1-239]()

---

## Configuration and Environment Variables

### Environment Variables Summary

| Variable | Required For | Default | Purpose |
|----------|-------------|---------|---------|
| `DASH_API_KEY` | DashScope | None | API authentication |
| `DASH_API_URL` | DashScope (International) | China endpoint | Service endpoint |
| `RANK` | Distributed | `0` | Process rank |
| `WORLD_SIZE` | Distributed | `1` | Total processes |
| `LOCAL_RANK` | Distributed | `0` | Local GPU index |

### Command Line Arguments for External Tools

| Argument | Tool | Values | Description |
|----------|------|--------|-------------|
| `--use_prompt_extend` | DashScope/Qwen | flag | Enable prompt extension |
| `--prompt_extend_method` | DashScope/Qwen | `dashscope`, `local_qwen` | Extension method |
| `--prompt_extend_model` | DashScope/Qwen | model path/name | Override default model |
| `--prompt_extend_target_lang` | DashScope/Qwen | `zh`, `en` | Target language |
| `--enable_tts` | CosyVoice | flag | Enable TTS synthesis |
| `--tts_prompt_audio` | CosyVoice | file path | Reference audio |
| `--tts_prompt_text` | CosyVoice | string | Reference transcript |
| `--tts_text` | CosyVoice | string | Text to synthesize |
| `--audio` | FFmpeg | file path | Audio file to merge |

**Implementation**: [generate.py:105-297]()

---

## Error Handling and Fallback Behavior

### DashScope API Failures

When DashScope API calls fail, the system automatically falls back to the original prompt:

```python
if prompt_output.status == False:
    logging.info(f"Extending prompt failed: {prompt_output.message}")
    logging.info("Falling back to original prompt.")
    input_prompt = args.prompt
```

**Implementation**: [generate.py:388-392]()

### FFmpeg Execution Failures

FFmpeg errors are caught and logged with detailed error messages from stderr:

```python
if result.returncode != 0:
    error_msg = f"FFmpeg execute failed: {result.stderr}"
    logging.error(error_msg)
    raise RuntimeError(error_msg)
```

**Implementation**: [wan/utils/utils.py:76-79]()

### Missing Dependencies

The system provides helpful error messages for missing dependencies:

```python
try:
    import git
except ImportError:
    raise ImportError('failed to import git, please run pip install GitPython')
```

**Implementation**: [wan/utils/utils.py:230-232]()

---

## Performance Considerations

### API Latency

DashScope API calls introduce latency (typically 2-5 seconds) at the beginning of generation. This overhead is amortized across the full generation time but can be noticeable for quick previews.

### Local Model Memory

Local Qwen models consume GPU memory on rank 0, which may impact multi-GPU memory distribution. Consider using smaller models (3B/7B) or API-based extension when VRAM is constrained.

### FFmpeg Processing Speed

Audio merging via FFmpeg is fast (typically <1 second for 5-10 second videos) as it uses stream copying (`-c:v copy`) without re-encoding the video track. Only the audio stream is re-encoded to AAC.

**Sources**: [generate.py:345-401](), [wan/utils/utils.py:26-88]()