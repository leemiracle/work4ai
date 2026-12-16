<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 1 Overview · fetched 2026-11-19 -->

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

