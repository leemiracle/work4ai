<!-- source: DeepWiki mcp.deepwiki.com · repo Wan-Video/Wan2.2 · page 2 Architecture · fetched 2026-11-19 -->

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

